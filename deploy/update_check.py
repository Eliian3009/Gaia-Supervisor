"""
update_check.py - Recherche les MAJ modele Ollama + apps Gaia (tache 5h, Mini-PC).

Lit la config depuis gaia_common (GAIA_BASE + gaia.json) -> aucune IP/chemin en dur.
Ecrit un flag d'update en cours (updating.lock) pour que restart_guard.py sache
ne pas redemarrer pendant une MAJ.
"""
import sys, os, time, subprocess, json
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
from core.gaia_common import cfg, PATHS

LOCK = Path(PATHS["base"]) / "updating.lock"


def log(msg: str):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] UPDATE {msg}"
    print(link := line)
    try:
        with open(Path(PATHS["logs"]) / "update_check.log", "a", encoding="utf-8") as f:
            f.write(link + "\n")
    except Exception:
        pass


def check_ollama_models():
    """Liste les modeles Ollama et verifie les MAJ disponibles (pull --dry-run)."""
    try:
        out = subprocess.run(["ollama", "list"], capture_output=True, text=True, timeout=30)
        models = [l.split()[0] for l in out.stdout.splitlines() if l.strip()]
        log(f"Modeles Ollama installes : {len(models)}")
        for m in models:
            # pull silencieux : Ollama ne telecharge que si update dispo
            r = subprocess.run(["ollama", "pull", m], capture_output=True, text=True, timeout=300)
            if "up to date" not in r.stdout.lower() and "already" not in r.stdout.lower():
                log(f"MAJ modele : {m}")
    except Exception as e:
        log(f"Erreur check modeles : {e}")


def check_git_apps():
    """Pull les MAJ du repo Gaia (si remote configure)."""
    try:
        r = subprocess.run(["git", "-C", str(HERE), "pull", "--ff-only"],
                           capture_output=True, text=True, timeout=60)
        if "Already up to date" not in r.stdout:
            log("MAJ apps Gaia via git pull")
    except Exception as e:
        log(f"Erreur git pull : {e}")


def main():
    LOCK.write_text(str(int(time.time())))
    log("Debut MAJ")
    try:
        check_ollama_models()
        check_git_apps()
    finally:
        try:
            LOCK.unlink()
        except Exception:
            pass
    log("Fin MAJ")


if __name__ == "__main__":
    main()
