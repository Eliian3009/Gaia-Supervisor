"""
kernel/transition_bridge.py — Pont dynamique entre le kernel Gaia-OS
et les 200 modules transition v301-v500.


Intègre les modules transition dans le kernel :
  1. Import dynamique (importlib) des modules v301-v500
  2. Réception d'événements EventBus → dispatch vers modules concernés
  3. Enregistrement des tâches périodiques au scheduler


Trust=0 : aucun secret ne transitte par le bridge. Les modules
transition sont des modules fonctionnels (IA orchestration, services,
devops, compliance) — ils n'accèdent qu'aux secrets via gaia_common.
"""
from __future__ import annotations

import os
import sys
import importlib
import importlib.util
import logging
from pathlib import Path
from typing import Any, Callable

import gaia_common as gc

logger = logging.getLogger("gaia.kernel.transition_bridge")

ROOT = Path(__file__).resolve().parents[1]
TRANSITION_DIRS = [
    ROOT / "modules_transition" / "v301_to_v400",
    ROOT / "modules_transition" / "v401_to_v500",
]

# Modules à ignorer (fichiers non-modules)
_SKIP = {"__pycache__", "__init__.py", "tests", "test_"}

# Cache des modules transition importés
_modules_cache: dict[str, Any] = {}

# Mapping événement → modules qui s'y intéressent
_EVENT_DISPATCH: dict[str, list[str]] = {
    "agenda.changed": ["multi_llm_orchestrator", "sync_agenda"],
    "network.status": ["wifi_force_recovery", "connection_hub"],
    "presence.detected": ["notifications", "mobile_sync"],
    "backup.due": ["sync_agenda", "backup_mobile"],
    "vision.ready": ["vision_3d", "imagegen"],
    "system.boot": ["product_finalize", "release_v300"],
    "security.event": ["security_suite", "product_finalize"],
    "knowledge.updated": ["knowledge", "knowledge_hub"],
}


def _discover_transition_modules() -> list[Path]:
    """Liste tous les modules transition (module_v*.py) à charger."""
    found: list[Path] = []
    for d in TRANSITION_DIRS:
        if not d.is_dir():
            logger.warning(f"Transition dir manquant: {d}")
            continue
        for f in sorted(d.glob("module_v*.py")):
            if f.stem not in _SKIP:
                found.append(f)
    return found


def import_transition_module(file_path: Path) -> str | None:
    """Import un module transition par son chemin de fichier.

    Trust=0 : le module est chargé dans un namespace isolé
    (module_transition_<stem>) pour éviter les collisions.
    """
    mod_name = f"module_transition_{file_path.stem}"
    if mod_name in _modules_cache:
        return mod_name
    try:
        spec = importlib.util.spec_from_file_location(mod_name, file_path)
        if spec is None or spec.loader is None:
            logger.error(f"spec None pour {file_path}")
            return None
        mod = importlib.util.module_from_spec(spec)
        sys.modules[mod_name] = mod
        spec.loader.exec_module(mod)
        _modules_cache[mod_name] = mod
        # Enregistre dans le registre du kernel si le module expose register()
        if hasattr(mod, "register"):
            try:
                mod.register()
            except Exception as exc:
                logger.warning(f"{mod_name}.register() failed: {exc}")
        return mod_name
    except Exception as exc:
        logger.error(f"Échec import {file_path.name}: {exc}")
        return None


def load_all_transition_modules() -> dict[str, int]:
    """Charge tous les modules transition en cache.

    Returns: {dossier: count_imported}
    """
    counts: dict[str, int] = {}
    for d in TRANSITION_DIRS:
        key = d.name
        cnt = 0
        for f in sorted(d.glob("module_v*.py")):
            if import_transition_module(f):
                cnt += 1
        counts[key] = cnt
    logger.info(f"Modules transition chargés: {counts} (total={sum(counts.values())})")
    return counts


def dispatch_event(event_type: str, payload: Any = None) -> int:
    """Dispatche un événement vers les modules transition intéressés.

    Returns: nombre de modules notifiés.
    """
    targets = _EVENT_DISPATCH.get(event_type, [])
    if not targets:
        return 0
    notified = 0
    for mod_name, mod in _modules_cache.items():
        mod_stem = mod_name.replace("module_transition_", "")
        for target in targets:
            if mod_stem == target or mod_stem.startswith(target):
                handler = getattr(mod, "on_event", None)
                if callable(handler):
                    try:
                        handler(event_type, payload)
                        notified += 1
                    except Exception as exc:
                        logger.warning(f"{mod_name}.on_event({event_type}) failed: {exc}")
    return notified


def register_transition_jobs(scheduler) -> int:
    """Enregistre les tâches périodiques des modules transition.

    Cherche un attribut `CRON` (list[tuple[str, float]]) dans chaque module.
    """
    count = 0
    for mod in _modules_cache.values():
        cron = getattr(mod, "CRON", None)
        if not cron or not isinstance(cron, list):
            continue
        mod_name = getattr(mod, "__name__", "unknown")
        for job_name, interval in cron:
            if isinstance(interval, (int, float)) and callable(job_name):
                scheduler.add(f"{mod_name}.{job_name.__name__}", interval, job_name)
                count += 1
    logger.info(f"Jobs transition enregistrés: {count}")
    return count


def status() -> dict[str, Any]:
    """Statut du bridge."""
    return {
        "ok": True,
        "modules_loaded": len(_modules_cache),
        "event_handlers": len(_EVENT_DISPATCH),
        "transition_dirs": [str(d) for d in TRANSITION_DIRS],
    }


# ── Auto-bootstrap ──
def bootstrap() -> None:
    """Initialise le bridge au démarrage du kernel."""
    load_all_transition_modules()
    bus = __import__("kernel.eventbus", fromlist=["get_bus"]).get_bus()
    bus.subscribe("kernel.started", lambda *_: register_transition_jobs(
        __import__("kernel.scheduler", fromlist=["get_scheduler"]).get_scheduler()
    ))
    logger.info("Transition bridge bootstrapped ✅")


if __name__ == "__main__":
    counts = load_all_transition_modules()
    print(f"Modules transition chargés: {counts}")
    print(f"Total: {sum(counts.values())}")
