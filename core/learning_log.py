"""M18 - Apprentissage supervisé LEGER LOCAL (Gaia-Supervisor).

Gaia note les retours utilisateur (correction, validation) et les rejoue
comme pistes d'amelioration. Pas de modele re-entraine : on stocke des faits
(validés/rejetés) et on les sert au daily_agent / M17.

100% offline. Reutilise memory_store.remember() (M6). Trust=0 : tout retour
est DONNEE. Aucune eval/exec/shell. Fichier JSONL atomique.
"""
import json
import os
import re
import threading
import time
from collections import deque
from datetime import datetime
from typing import Any, Dict, List, Optional

try:
    from gaia_common.cfg import get_config
except Exception:  # pragma: no cover - fallback si config indisponible
    def get_config(key: str, default: Any = None) -> Any:
        return default

def _fallback_remember(
    *,
    text: str,
    category: str,
    weight: float,
    sujet: str,
) -> None:
    """No-op compatible avec l'API M6 lorsque le stockage est absent."""
    return None


try:
    from memory_store import remember
    _memory_store_import_error: Exception | None = None
except Exception as exc:  # pragma: no cover - M6 optionnel
    _memory_store_import_error = exc
    remember = _fallback_remember
    print(f"[M18] memory_store indisponible: {exc}")

# Configuration centralisée (pas de chemins en dur)
_MEM_ROOT = get_config("memory.dir", os.path.join(os.path.expanduser("~"), "Gaia", "memory"))
LEARN_FILE = os.path.join(_MEM_ROOT, "learning_log.jsonl")

_lock = threading.Lock()
# "oubli[eé]e?" matche oubli, oubliée, oublié
FEEDBACK_RE = re.compile(r"^(oui|non|corrige|appris|oubli[eé]e?)\b", re.I)


def _append(entry: Dict[str, Any]) -> bool:
    """Ecrit une entrée JSONL de façon atomique (lock + flush)."""
    try:
        os.makedirs(_MEM_ROOT, exist_ok=True)
        line = json.dumps(entry, ensure_ascii=False) + "\n"
        with _lock, open(LEARN_FILE, "a", encoding="utf-8") as f:
            f.write(line)
            f.flush()
            os.fsync(f.fileno())
        return True
    except OSError as e:
        # Log minimal sans dépendance externe
        print(f"[M18] Erreur écriture learning_log: {e}")
        return False


def record_feedback(text: str, kind: Optional[str] = None, source: str = "user") -> Dict[str, Any]:
    """Enregistre un retour utilisateur comme signal d'apprentissage.

    Args:
        text: Contenu du retour (max 500 chars).
        kind: Type explicite ("validate", "reject", "correct", "note"...) ; si None, déduit du texte.
        source: Origine ("user", "agent", "system"...).

    Returns:
        Dict avec ok (bool), entry (dict) ou error (str).
    """
    text = (text or "").strip()[:500]
    if not text:
        return {"ok": False, "error": "vide"}

    if kind is None:
        # Détection simple : mots-clés au début -> validate, sinon note
        kind = "validate" if FEEDBACK_RE.match(text) else "note"

    entry = {
        "ts": time.time(),
        "iso": datetime.now().isoformat(timespec="seconds"),
        "source": source,
        "kind": kind,
        "text": text,
    }
    ok = _append(entry)

    # Croisement avec M6 (best-effort, ne doit jamais planter M18)
    try:
        remember(text=text, category=kind, weight=1.0, sujet=f"feedback:{kind}")
    except Exception as e:  # pragma: no cover - défensif
        print(f"[M18] remember() a échoué: {e}")

    return {"ok": ok, "entry": entry}


def list_recent(limit: int = 20) -> List[Dict[str, Any]]:
    """Lit les N derniers signaux (du plus récent au plus ancien) sans tout charger.

    Utilise deque(maxlen=limit) pour lire la queue du fichier efficacement.
    """
    if limit <= 0:
        return []
    try:
        with open(LEARN_FILE, encoding="utf-8") as f:
            # deque garde seulement les dernières lignes
            last_lines = deque(f, maxlen=limit)
    except FileNotFoundError:
        return []
    except OSError as e:
        print(f"[M18] Erreur lecture learning_log: {e}")
        return []

    out: List[Dict[str, Any]] = []
    for line in reversed(last_lines):  # plus récent en premier
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def info() -> Dict[str, Any]:
    return {
        "module": "M18",
        "offline": True,
        "store": LEARN_FILE,
        "reuses": "memory_store.remember (M6)",
    }