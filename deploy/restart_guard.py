#!/usr/bin/env python3
"""
restart_guard.py - Redémarrage auto du Mini-PC à 6h (sauf MAJ en cours).

Lit la config depuis gaia_common -> aucune IP/chemin en dur.
Si updating.lock existe (MAJ 5h en cours), on skip le reboot et on réessaie +1h (via scheduler).
"""
import sys
import os
import time
import subprocess
import platform
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
from core.gaia_common import cfg, PATHS

LOCK = Path(PATHS["base"]) / "updating.lock"
RETRY_HOUR = 7  # informationnel : le scheduler doit relancer à 7h si lock présent à 6h
STALE_LOCK_SECONDS = 7200  # 2h


def log(msg: str):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] RESTART {msg}"
    print(line)
    log_dir = Path(PATHS["logs"])
    try:
        log_dir.mkdir(parents=True, exist_ok=True)
        with open(log_dir / "restart_guard.log", "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass  # ne pas planter le guard pour un souci de log


def reboot_system() -> int:
    """Lance le reboot selon l'OS. Retourne le code de retour de la commande."""
    system = platform.system().lower()
    try:
        if system == "windows":
            # /r = reboot, /t 0 = délai 0s, /f = forcer la fermeture des apps
            return subprocess.run(["shutdown", "/r", "/t", "0", "/f"], check=False).returncode
        elif system == "linux":
            return subprocess.run(["reboot"], check=False).returncode
        else:
            log(f"OS non supporté pour reboot auto: {system}")
            return 1
    except Exception as e:
        log(f"Erreur lors du reboot: {e}")
        return 1


def main() -> int:
    if LOCK.exists():
        try:
            content = LOCK.read_text().strip()
            lock_time = float(content) if content else 0.0
        except (ValueError, OSError):
            lock_time = 0.0

        age = time.time() - lock_time
        if age > STALE_LOCK_SECONDS:
            log("Lock stale (>2h) -> suppression + reboot")
            try:
                LOCK.unlink()
            except OSError:
                pass
        else:
            log(f"MAJ en cours (lock présent, age={int(age)}s) -> skip reboot, retry {RETRY_HOUR}h")
            return 0

    log("Reboot planifié")
    return reboot_system()


if __name__ == "__main__":
    sys.exit(main())