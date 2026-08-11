"""core/feedback_lora.py — V162 : feedback → LoRA.

Boucle d'amélioration du MODÈLE : les corrections utilisateur (V154,
feedback_learning) sont transformées en paires instruction/réponse pour
le fine-tune LoRA (V131, lora_finetune) — le modèle maison apprend du
retour réel.

  - export_dataset()      : feedbacks traités -> dataset LoRA (train/test)
  - collect()             : ajoute les feedbacks non encore exportés
  - fine_tune(steps)      : lance l'entraînement LoRA (V131) sur le dataset
  - last_run()            : dernier rapport d'entraînement

Persistance : <GAIA_BASE>/state/feedback_lora.json {exported: [...], runs}.
Trust=0 : les feedbacks sont des paires texte->intent VALIDÉES (V154) ;
aucun secret possible (le contenu est borné et déjà validé en amont).
"""
from __future__ import annotations

import os
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

try:
    from core.state_store import write_json, read_json
except Exception:  # pragma: no cover
    write_json = read_json = None

_lock = threading.RLock()

# templates instruction par intent (le prompt du modèle maison V131)
_INTENT_PROMPT = {
    "meteo": "Donne la météo demandée de façon concise.",
    "agenda": "Gère le rendez-vous ou l'événement demandé.",
    "mail": "Prépare le mail demandé (brouillon si besoin).",
    "domotique": "Exécute la commande domotique demandée.",
    "camera": "Décris ce que voit la caméra demandée.",
    "presence": "Donne l'état de présence à la maison.",
    "fichiers": "Trouve ou ouvre le fichier demandé.",
    "rappel": "Enregistre le rappel demandé.",
    "code": "Analyse le problème de code et propose un correctif.",
    "plan": "Organise le planning demandé.",
    "3d": "Conçois l'objet 3D demandé.",
    "recherche": "Recherche l'information demandée.",
    "systeme": "Donne l'état du système demandé.",
    "traduction": "Traduis le texte demandé.",
}


def _state_path() -> Path:
    env = os.environ.get("GAIA_BASE")
    if env:
        return Path(env) / "state" / "feedback_lora.json"
    try:
        if gc is not None:
            p = gc.cfg("base", "")
            base = Path(str(p)) if p else Path.cwd()
        else:
            base = Path.cwd()
    except Exception:
        base = Path.cwd()
    return base / "state" / "feedback_lora.json"


def _load() -> Dict[str, Any]:
    if read_json is not None:
        try:
            data = read_json(_state_path(), default=None)
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    if _state_path().is_file():
        import json
        try:
            data = json.loads(_state_path().read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except Exception:
            pass
    return {"exported": [], "runs": []}


def _save(data: Dict[str, Any]) -> None:
    if write_json is not None:
        try:
            write_json(_state_path(), data)
            return
        except Exception:
            pass
    _state_path().parent.mkdir(parents=True, exist_ok=True)
    import json
    _state_path().write_text(json.dumps(data, indent=2, ensure_ascii=False),
                             encoding="utf-8")


def _pending_feedbacks() -> List[Dict[str, Any]]:
    """Feedbacks traités par V154 (processed) — source de vérité."""
    try:
        from core import feedback_learning as fl
        st = fl.stats()
        n = st.get("processed", 0)
        # on reconstruit via la liste processed du module V154
        data = fl._load()
        processed = data.get("processed", [])
        return [{"text": t, "intent": i} for (t, i) in processed]
    except Exception:
        return []


def collect() -> Dict[str, Any]:
    """Ajoute les feedbacks non encore exportés au dataset LoRA."""
    with _lock:
        data = _load()
        # normalise exported en tuples (le JSON relit des listes)
        exported = set()
        for e in data.get("exported", []):
            exported.add(tuple(e) if isinstance(e, (list, tuple)) else (e, ""))
        feedbacks = _pending_feedbacks()
        added = 0
        for fb in feedbacks:
            key = (fb["text"].lower(), fb["intent"])
            if key in exported:
                continue
            exported.add(key)
            added += 1
        data["exported"] = [list(k) for k in sorted(exported)]
        _save(data)
        return {"ok": True, "added": added, "total": len(exported)}


def export_dataset() -> Dict[str, Any]:
    """Exporte les feedbacks collectés en dataset LoRA (train/test 8/2).

    Retourne {ok, train, test} — paires {in, out} au format V131.
    """
    collect()  # synchronise d'abord
    with _lock:
        data = _load()
        exported = []
        for e in data.get("exported", []):
            if isinstance(e, (list, tuple)) and len(e) == 2:
                exported.append((e[0], e[1]))
    examples = []
    for text, intent in exported:
        prompt = _INTENT_PROMPT.get(intent, "Réponds de façon concise et utile.")
        out = f"[{intent}] {text}"
        examples.append({"in": f"{prompt} {text}", "out": out})
    if not examples:
        return {"ok": True, "train": [], "test": [], "count": 0}
    k = max(1, int(len(examples) * 0.2))
    return {"ok": True, "train": examples[:-k], "test": examples[-k:],
            "count": len(examples)}


def fine_tune(steps: int = 60, lr: float = 2e-4,
              output_dir: Optional[str] = None) -> Dict[str, Any]:
    """Lance le fine-tune LoRA (V131) sur le dataset feedback.

    Retourne le rapport de lora_finetune (ppl_base, ppl_lora, delta).
    """
    ds = export_dataset()
    if ds["count"] == 0:
        return {"ok": False, "error": "aucun feedback à apprendre"}
    try:
        from modules import lora_finetune as lf
        # injecte le dataset feedback dans le module V131 (monkeypatch léger)
        orig = lf._DATASET_EXAMPLES
        lf._DATASET_EXAMPLES = ds["train"] or orig
        try:
            r = lf.train(steps=steps, lr=lr, output_dir=output_dir)
        finally:
            lf._DATASET_EXAMPLES = orig
        if r.get("ok"):
            with _lock:
                data = _load()
                runs = data.setdefault("runs", [])
                runs.append({"ts": time.time(), "steps": steps,
                             "ppl_base": r.get("ppl_base"),
                             "ppl_lora": r.get("ppl_lora"),
                             "samples": ds["count"]})
                data["runs"] = runs[-10:]
                _save(data)
        return r
    except Exception as exc:
        return {"ok": False, "error": f"fine_tune: {exc}"}


def last_run() -> Optional[Dict[str, Any]]:
    with _lock:
        data = _load()
        runs = data.get("runs", [])
        return runs[-1] if runs else None


def stats() -> Dict[str, Any]:
    with _lock:
        data = _load()
    return {"module": "feedback_lora.py",
            "exported": len(data.get("exported", [])),
            "runs": len(data.get("runs", [])),
            "last": data.get("runs", [])[-1] if data.get("runs") else None}


if __name__ == "__main__":
    import json
    print(json.dumps(stats(), indent=2, ensure_ascii=False))
