"""
hardware_diag.py - Diagnostic matériel local (Gaia).

Inspiré de Projet-JARVIS (MIT), 100% offline. Renvoie un dict décrivant CPU /
RAM / disque via psutil quand disponible, sinon des fallbacks basés sur les
modules standard (os / sys / shutil). L'absence de psutil ne doit JAMAIS lever
d'exception : on dégrade gracieusement.
"""
import os
import sys
import shutil
import platform

try:
    import psutil  # type: ignore
    _HAS_PSUTIL = True
except Exception:
    psutil = None
    _HAS_PSUTIL = False


def _cpu_info() -> dict:
    """Infos CPU (nb de cœurs, charge si dispo)."""
    info = {"processor": platform.processor() or platform.machine()}
    if _HAS_PSUTIL:
        info["logical_cores"] = psutil.cpu_count(logical=True)
        info["physical_cores"] = psutil.cpu_count(logical=False)
        try:
            info["percent"] = psutil.cpu_percent(interval=0.1)
        except Exception:
            info["percent"] = None
    else:
        info["logical_cores"] = os.cpu_count()
        info["physical_cores"] = None
        info["percent"] = None
    return info


def _ram_info() -> dict:
    """Infos RAM (total / disponible en octets)."""
    if _HAS_PSUTIL:
        vm = psutil.virtual_memory()
        return {"total": vm.total, "available": vm.available, "percent": vm.percent}
    # Fallback : pas de mesure fiable cross-plateforme sans psutil
    total = None
    try:
        # POSIX : sysconf ; absent sous Windows -> None
        total = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
    except (AttributeError, ValueError, OSError):
        total = None
    return {"total": total, "available": None, "percent": None}


def _disk_info(path: str = None) -> dict:
    """Infos disque (total / libre en octets) via shutil (toujours dispo)."""
    if path is None:
        path = "C:\\" if os.name == "nt" else "/"
    try:
        usage = shutil.disk_usage(path)
        return {"path": path, "total": usage.total, "free": usage.free,
                "used": usage.used}
    except Exception as e:
        return {"path": path, "total": None, "free": None, "used": None,
                "error": str(e)}


def diagnose(disk_path: str = None) -> dict:
    """Renvoie un diagnostic matériel complet sous forme de dict.

    Ne lève jamais d'exception : chaque section a un fallback.
    """
    return {
        "psutil": _HAS_PSUTIL,
        "platform": {
            "system": platform.system(),
            "release": platform.release(),
            "python": sys.version.split()[0],
        },
        "cpu": _cpu_info(),
        "ram": _ram_info(),
        "disk": _disk_info(disk_path),
    }
