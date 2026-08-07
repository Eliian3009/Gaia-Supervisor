"""
kernel/boot.py — Séquence de boot Gaia-OS.
Point d'entrée pour les scripts externes (os.py, supervisor.py).
"""

import logging
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

HERE = Path(__file__).resolve().parent

# Configuration du logger
logger = logging.getLogger("gaia.boot")
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)


def ensure_syspath(root: Optional[Path] = None) -> None:
    """Injette les chemins indispensables dans sys.path.
    
    Les répertoires sont lus depuis la config si dispo, sinon fallback par défaut.
    """
    root = root or HERE.parent
    # Tentative de lecture depuis gaia_common.cfg (source unique de config)
    extra_dirs: List[str] = ["core", "modules", "kernel"]
    try:
        from gaia_common.cfg import get_config  # type: ignore
        cfg = get_config()
        if hasattr(cfg, "syspath_dirs") and isinstance(cfg.syspath_dirs, (list, tuple)):
            extra_dirs = list(cfg.syspath_dirs)
    except Exception:
        # Config absente ou invalide : on garde les défauts
        pass

    for d_name in extra_dirs:
        d = str(root / d_name)
        if d not in sys.path:
            sys.path.insert(0, d)
            logger.debug("Ajouté au sys.path: %s", d)


def boot_os(root: Optional[str] = None, discover: bool = True) -> Dict[str, Any]:
    """Point d'entrée unique pour démarrer Gaia-OS.
    
    Args:
        root: Racine du projet (None = auto-détection depuis ce fichier).
        discover: Si True, découverte automatique des services.
    
    Returns:
        Dict avec clés: kernel, audit, root, success, error.
    """
    # Injection des chemins AVANT les imports relatifs qui en dépendent
    ensure_syspath(Path(root) if root else None)

    # Imports locaux (après ensure_syspath pour éviter ModuleNotFoundError)
    try:
        from .kernel import Kernel
        from .eventbus import reset_bus, get_bus
        from .service import reset_registry, get_registry
        from .audit import Gaialyzer
    except ImportError as e:
        logger.exception("Import critique échoué")
        return {
            "kernel": None,
            "audit": {"clean": False, "failures": 1, "warnings": 0},
            "root": str(root or HERE.parent),
            "success": False,
            "error": f"ImportError: {e}",
        }

    # Reset complet (évite les states résiduels)
    try:
        reset_bus()
        reset_registry()
    except Exception as e:
        logger.warning("Reset bus/registry partiel: %s", e)

    # Audit de pré-boot
    proj = Path(root) if root else HERE.parent
    audit_report = {"clean": False, "failures": 0, "warnings": 0}
    try:
        g = Gaialyzer(str(proj))
        audit_ok = g.run()
        audit_report = {
            "clean": bool(audit_ok),
            "failures": len(getattr(g, "failures", [])),
            "warnings": len(getattr(g, "warnings", [])),
        }
    except Exception as e:
        logger.exception("Audit pré-boot échoué")
        audit_report = {
            "clean": False,
            "failures": 1,
            "warnings": 0,
            "error": str(e),
        }

    # Initialisation du kernel
    kernel = None
    try:
        kernel = Kernel(root=str(proj))
        kernel.boot(discover=discover)
    except Exception as e:
        logger.exception("Boot kernel échoué")
        return {
            "kernel": kernel,
            "audit": audit_report,
            "root": str(proj),
            "success": False,
            "error": f"Kernel boot failed: {e}",
        }

    return {
        "kernel": kernel,
        "audit": audit_report,
        "root": str(proj),
        "success": True,
        "error": None,
    }


def format_boot_report(result: Dict[str, Any]) -> str:
    """Formatte le rapport de boot pour la console (défensif)."""
    kernel = result.get("kernel")
    audit = result.get("audit", {})
    lines = []
    lines.append("═══ Gaia-OS Boot ═══")
    
    if audit.get("clean"):
        lines.append(f"  ✓ Audit: clean ({audit.get('failures', 0)} failures, {audit.get('warnings', 0)} warnings)")
    else:
        lines.append(f"  ⚠ Audit: {audit.get('failures', '?')} failures, {audit.get('warnings', '?')} warnings")
        if "error" in audit:
            lines.append(f"    Erreur: {audit['error']}")

    if kernel is None:
        lines.append("  ✗ Kernel: non initialisé")
        if result.get("error"):
            lines.append(f"    Erreur: {result['error']}")
        return "\n".join(lines)

    # État kernel
    state = getattr(kernel, "state", "unknown")
    lines.append(f"  ✓ Kernel: {state}")

    # Services
    registry = getattr(kernel, "registry", None)
    if registry is not None:
        try:
            all_services = registry.all() if hasattr(registry, "all") else []
            lines.append(f"  ✓ Services: {len(all_services)} enregistrés")
            
            resolve_order = registry.resolve_order() if hasattr(registry, "resolve_order") else []
            for name in resolve_order:
                svc = registry.get(name) if hasattr(registry, "get") else None
                if svc:
                    icon = "✓" if getattr(svc, "is_running", False) else " "
                    svc_state = getattr(getattr(svc, "state", None), "value", "unknown")
                    lines.append(f"    {icon} {name} [{svc_state}]")
        except Exception as e:
            logger.warning("Erreur lors du listage des services: %s", e)
            lines.append("  ⚠ Services: erreur de lecture")
    else:
        lines.append("  ✗ Registry: non disponible")

    # Uptime
    try:
        status = kernel.status() if hasattr(kernel, "status") else {}
        uptime = status.get("uptime", "?")
        lines.append(f"  ✓ Temps: {uptime}s")
    except Exception:
        lines.append("  ✓ Temps: ?")

    return "\n".join(lines)