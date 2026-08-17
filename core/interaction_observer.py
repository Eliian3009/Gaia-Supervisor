"""core/interaction_observer.py - Registre observabilite boot + interactions.

Trace chaque comportement de l'app pendant le boot et les interactions
utilisateur (switch panneau, clic sous-onglet nav, appel tool, defaut).
Ecrit dans logs/interactions.log (horodate + contexte). Sert a produire
un rapport des comportements reels pour correction (framework Superviseur Ga-ia).

Hook non bloquant : jamais d'exception vers l'app (try/except partout).
"""
from __future__ import annotations

import json
import logging
import os
import threading
from datetime import datetime, timezone
from typing import Any, Optional

_LOG_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs", "interactions.log")
_lock = threading.Lock()
_logger: Optional[logging.Logger] = None


def _ensure_logger() -> logging.Logger:
    global _logger
    if _logger is None:
        os.makedirs(os.path.dirname(_LOG_PATH), exist_ok=True)
        lg = logging.getLogger("gaia.interactions")
        lg.setLevel(logging.INFO)
        lg.handlers.clear()
        fh = logging.FileHandler(_LOG_PATH, encoding="utf-8")
        fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        lg.addHandler(fh)
        lg.propagate = False
        _logger = lg
    return _logger


def _ts() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def record(kind: str, **fields: Any) -> None:
    """Enregistre un evenement d'interaction/comportement (non bloquant)."""
    try:
        rec = {"t": _ts(), "kind": kind}
        rec.update({k: v for k, v in fields.items() if v is not None})
        _ensure_logger().info(json.dumps(rec, ensure_ascii=False))
    except Exception:
        pass


# --- Hooks semantiques ---
def boot_stage(stage: str, ok: bool = True, detail: str = "") -> None:
    record("boot", stage=stage, ok=ok, detail=detail)


def panel_switch(app_id: str, index: int = -1, ms: float = 0.0, ok: bool = True) -> None:
    record("panel_switch", app_id=app_id, index=index, ms=round(ms, 1), ok=ok)


def nav_sub_tab(main_tab: str, sub_label: str, app_id: str, detail: Any = None) -> None:
    record("nav_sub_tab", main_tab=main_tab, sub_label=sub_label, app_id=app_id,
           detail=detail)


def tool_call(tool: str, app_id: str = "", ok: bool = True, error: str = "") -> None:
    record("tool_call", tool=tool, app_id=app_id, ok=ok, error=error[:200])


def defect(context: str, exc: BaseException) -> None:
    record("defect", context=context, exc_type=type(exc).__name__,
           error=str(exc)[:200])


def report_path() -> str:
    return _LOG_PATH


def summarize() -> dict:
    """Lit le log et produit un resume des comportements (comptes par kind)."""
    counts: dict[str, int] = {}
    last: dict[str, Any] = {}
    try:
        with open(_LOG_PATH, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or " " not in line:
                    continue
                msg = line.split(" ", 2)[-1]
                # msg = "LEVEL JSON" -> retirer le niveau (tout avant le 1er espace)
                if " " in msg:
                    msg = msg.split(" ", 1)[1]
                if not msg.strip().startswith("{"):
                    idx = line.find("{")
                    msg = line[idx:] if idx >= 0 else msg
                try:
                    rec = json.loads(msg)
                except Exception:
                    continue
                k = rec.get("kind", "?")
                counts[k] = counts.get(k, 0) + 1
                last[k] = rec
    except FileNotFoundError:
        pass
    return {"counts": counts, "last": last, "log": _LOG_PATH}
