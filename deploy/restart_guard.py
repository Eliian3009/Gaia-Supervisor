"""
restart_guard.py - Redemarrage auto du Mini-PC a 6h (sauf MAJ en cours).

Lit la config depuis gaia_common -> aucune IP/chemin en dur.
Si updating.lock existe (MAJ 5h en cours), on skip le reboot et on reessaye +1h.
"""
import sys, os, time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
from core.gaia_common import cfg, PATHS

LOCK = Path(PATHS["base"]) / "updating.lock"
RETRY_HOUR = 7  # si MAJ en cours a 6h, on retente a 7h


def log(msg: str):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] RESTART {msg}"
    print(link := line)
    try:
        with open(Path(PATHS["logs"]) / "restart_guard.log", "a", encoding="utf-8") as f:
            f.write(link + "\n")
    except Exception:
        pass


def main():
    if LOCK.exists():
        age = time.time() - float(LOCK.read_text().strip() or 0)
        # si le lock a plus de 2h, il est stale -> on le vire et on reboot
        if age > 7200:
            log("Lock stale (>2h) -> suppression + reboot")
            LOCK.unlink()
        else:
            log("MAJ en cours (lock present) -> skip reboot, retry 7h")
            return
    log("Reboot planifie")
    # reboot propre (Windows) ; sur Linux Mini-PC : subprocess.run(['reboot'])
    os.system("shutdown /r /t 0")


if __name__ == "__main__":
    main()
