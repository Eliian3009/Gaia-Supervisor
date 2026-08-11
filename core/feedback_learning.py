"""core/feedback_learning.py — V154 : auto-apprentissage par feedback.

Boucle d'amélioration continue du routeur V130 : quand une prédiction est
corrigée par l'utilisateur (feedback), le nouvel exemple est ajouté au
dataset maison et le classifieur est RÉ-ENTRAÎNÉ (incrémental, léger :
TF-IDF + LinearSVC, ~1 s sur CPU).

  - report_feedback(text, intent_corrige) : enregistre + ajoute au dataset
  - retrain()                              : ré-entraîne intent_router (V130)
  - pending_feedback() / pending_count()   : file d'attente (flush différé)
  - stats()                                : nb feedbacks, accuracy avant/après

Persistance : <GAIA_BASE>/state/feedback.json {pending: [...], processed: n}.
Déduplication : un feedback identique (texte + intent) déjà traité est ignoré.
Trust=0 : le feedback ne PEUT PAS exécuter de code — uniquement des exemples
texte -> intent valides (validés contre les intents du routeur V130).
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
_MAX_PENDING = 500  # file bornée (Trust=0 : jamais de fuite mémoire)


def _state_path() -> Path:
    env = os.environ.get("GAIA_BASE")
    if env:
        return Path(env) / "state" / "feedback.json"
    try:
        if gc is not None:
            p = gc.cfg("base", "")
            base = Path(str(p)) if p else Path.cwd()
        else:
            base = Path.cwd()
    except Exception:
        base = Path.cwd()
    return base / "state" / "feedback.json"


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
    return {"pending": [], "processed": [], "retrains": 0}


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


def _valid_intents() -> set:
    try:
        from core import intent_router as ir
        return set(ir._DATASET.keys())
    except Exception:
        return set()


def report_feedback(text: str, intent: str) -> Dict[str, Any]:
    """Enregistre une correction. Retourne {ok, dedup?}."""
    text = (text or "").strip()
    intent = (intent or "").strip().lower()
    if not text:
        return {"ok": False, "error": "texte vide"}
    valid = _valid_intents()
    if intent not in valid:
        return {"ok": False,
                "error": f"intent inconnu: {intent} (valides: {sorted(valid)[:8]}...)"}
    with _lock:
        data = _load()
        pending = data.setdefault("pending", [])
        processed = data.setdefault("processed", [])
        # dédup : déjà traité ou déjà en attente
        key = (text.lower(), intent)
        if key in processed or key in [(p["text"].lower(), p["intent"]) for p in pending]:
            return {"ok": True, "dedup": True}
        if len(pending) >= _MAX_PENDING:
            return {"ok": False, "error": "file de feedbacks pleine"}
        pending.append({"text": text, "intent": intent, "ts": time.time()})
        _save(data)
        return {"ok": True, "dedup": False, "pending": len(pending)}


def pending_feedback() -> List[Dict[str, Any]]:
    with _lock:
        data = _load()
        return list(data.get("pending", []))


def pending_count() -> int:
    return len(pending_feedback())


def retrain() -> Dict[str, Any]:
    """Ré-entraîne le routeur V130 avec les feedbacks en attente.

    Ajoute les exemples au dataset maison (en mémoire), entraîne, puis
    marque les feedbacks comme traités. Retourne {ok, processed, acc}.
    """
    with _lock:
        data = _load()
        pending = data.get("pending", [])
        if not pending:
            return {"ok": True, "processed": 0, "acc": None, "message": "rien à apprendre"}
        processed = data.setdefault("processed", [])
        try:
            from core import intent_router as ir
            # 1) ajoute les exemples au dataset (en mémoire, pas de rewrite)
            added = 0
            for fb in pending:
                key = (fb["text"].lower(), fb["intent"])
                if key in processed:
                    continue
                ir._DATASET.setdefault(fb["intent"], []).append(fb["text"])
                processed.append(key)
                added += 1
            # 2) ré-entraîne (fit + évaluation croisée)
            model, acc = ir.train_and_eval()
            # 3) vide la file
            data["pending"] = []
            data["retrains"] = data.get("retrains", 0) + 1
            _save(data)
            return {"ok": True, "processed": added, "acc": acc,
                    "retrains": data["retrains"]}
        except Exception as exc:
            return {"ok": False, "error": f"retrain: {exc}"}


def stats() -> Dict[str, Any]:
    with _lock:
        data = _load()
    return {"module": "feedback_learning.py",
            "pending": len(data.get("pending", [])),
            "processed": len(data.get("processed", [])),
            "retrains": data.get("retrains", 0)}


if __name__ == "__main__":
    import json
    print(json.dumps(stats(), indent=2, ensure_ascii=False))
