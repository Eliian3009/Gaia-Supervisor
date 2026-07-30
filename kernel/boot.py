"""
kernel/boot.py — Séquence de boot Gaia-OS.
Point d'entrée pour les scripts externes (os.py, supervisor.py).
"""

import os
import sys
import time
from pathlib import Path
from typing import Optional

HERE = Path(__file__).resolve().parent


def ensure_syspath(root: Path = None):
    """Injette les chemins indispensables."""
    root = root or HERE.parent
    for d in [str(root), str(root / "core"), str(root / "modules"), str(root / "kernel")]:
        if d not in sys.path:
            sys.path.insert(0, d)


def boot_os(root: str = None, discover: bool = True) -> dict:
    """Point d'entrée unique pour démarrer Gaia-OS.
    
    Retourne un dict avec le statut et le kernel.
    """
    from .kernel import Kernel
    from .eventbus import reset_bus, get_bus
    from .service import reset_registry, get_registry
    from .audit import Gaialyzer

    # Reset complet (évite les states résiduels)
    reset_bus()
    reset_registry()

    # Audit de pré-boot
    proj = Path(root or HERE.parent)
    g = Gaialyzer(str(proj))
    audit_ok = g.run()
    audit_report = {
        "clean": audit_ok,
        "failures": len(g.failures),
        "warnings": len(g.warnings),
    }

    # Initialisation du kernel
    kernel = Kernel(root=str(proj))
    kernel.boot(discover=discover)

    return {
        "kernel": kernel,
        "audit": audit_report,
        "root": str(proj),
    }


def format_boot_report(result: dict) -> str:
    """Formatte le rapport de boot pour la console."""
    kernel = result["kernel"]
    audit = result["audit"]
    lines = []
    lines.append("═══ Gaia-OS Boot ═══")
    if audit["clean"]:
        lines.append(f"  ✓ Audit: clean ({audit['failures']} failures, {audit['warnings']} warnings)")
    else:
        lines.append(f"  ⚠ Audit: {audit['failures']} failures, {audit['warnings']} warnings")

    lines.append(f"  ✓ Kernel: {kernel.state}")
    lines.append(f"  ✓ Services: {len(kernel.registry.all())} enregistrés")

    # Détail des services
    for name in kernel.registry.resolve_order():
        svc = kernel.registry.get(name)
        if svc:
            icon = "✓" if svc.is_running else " "
            lines.append(f"    {icon} {name} [{svc.state.value}]")
    lines.append(f"  ✓ Temps: {kernel.status()['uptime']}s")
    return "\n".join(lines)
