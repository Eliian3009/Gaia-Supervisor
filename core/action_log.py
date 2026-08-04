"""Journalisation des actions utilisateur + erreurs pour diagnostic Gaia-Opal.

Active par variable d'env GAIA_ACTION_LOG=1.
Chaque action (clic, appel d'outil, set_status ER/OK) est appendee en JSON
dans logs/actions-YYYYMMDD.log. Permet de rejouer/relier les actions au bug.

Norme: aucun chemin en dur -> racine = GAIA_BASE ou CWD. logs/ cree a la volee.
"""
from __future__ import annotations

import json
import os
import sys
import threading
from datetime import datetime
from pathlib import Path

_LOCK = threading.Lock()
_ENABLED = os.environ.get("GAIA_ACTION_LOG", "0") == "1"
_STREAM = None


def _log_path() -> Path:
    base = os.environ.get("GAIA_BASE") or os.environ.get("GAIA_BASE_DIR") or "."
    d = Path(base) / "logs"
    d.mkdir(parents=True, exist_ok=True)
    return d / f"actions-{datetime.now().strftime('%Y%m%d')}.log"


def set_enabled(on: bool) -> None:
    global _ENABLED
    _ENABLED = bool(on)


def log_action(panel: str, action: str, ok: bool | None = None, detail: str = "") -> None:
    """Enregistre une action utilisateur (ou erreur) dans le log d'actions."""
    if not _ENABLED:
        return
    try:
        rec = {
            "ts": datetime.now().isoformat(timespec="seconds"),
            "panel": str(panel),
            "action": str(action),
            "ok": (True if ok is True else False if ok is False else None),
            "detail": str(detail)[:400],
        }
        line = json.dumps(rec, ensure_ascii=False)
        with _LOCK:
            with _log_path().open("a", encoding="utf-8") as f:
                f.write(line + "\n")
    except Exception:
        # jamais faire crasher l'UI pour un log
        pass


def log_error(panel: str, action: str, exc: Exception | str) -> None:
    """Raccourci pour logger une exception sur une action."""
    msg = exc if isinstance(exc, str) else f"{type(exc).__name__}: {exc}"
    log_action(panel, action, ok=False, detail=msg)
