"""
update_check.py - Recherche les MAJ modèle Ollama + apps Gaia (tâche 5h, Mini-PC).

Lit la config depuis gaia_common (GAIA_BASE + gaia.json) -> aucune IP/chemin en dur.
Écrit un flag d'update en cours (updating.lock) pour que restart_guard.py sache
ne pas redémarrer pendant une MAJ.
"""
import sys
import os
import time
import subprocess
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
from core.gaia_common import cfg, PATHS

LOCK = Path(PATHS["base"]) / "updating.lock"
LOCK_MAX_AGE = 3600  # 1h : lock considéré périmé si plus vieux


def log(msg: str):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] UPDATE {msg}"
    print(line)
    try:
        log_dir = Path(PATHS["logs"])
        log_dir.mkdir(parents=True, exist_ok=True)
        with open(log_dir / "update_check.log", "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass  # best-effort logging


def _is_lock_stale() -> bool:
    """True si le lock existe et a plus de LOCK_MAX_AGE secondes."""
    try:
        if not LOCK.exists():
            return False
        age = time.time() - LOCK.stat().st_mtime
        return age > LOCK_MAX_AGE
    except Exception:
        return True  # en cas d'erreur, on considère le lock comme périmé


def _acquire_lock() -> bool:
    """Tente de créer le lock. Retourne False si un lock valide existe déjà."""
    if LOCK.exists() and not _is_lock_stale():
        log("Lock actif détecté, une MAJ est déjà en cours")
        return False
    try:
        # Nettoie un éventuel lock périmé
        if LOCK.exists():
            LOCK.unlink()
        LOCK.write_text(str(int(time.time())))
        return True
    except Exception as e:
        log(f"Impossible de créer le lock : {e}")
        return False


def _release_lock():
    try:
        if LOCK.exists():
            LOCK.unlink()
    except Exception:
        pass


def _run_cmd(cmd: list[str], timeout: int, description: str) -> subprocess.CompletedProcess | None:
    """Exécute une commande de façon sécurisée, loggue les erreurs."""
    try:
        return subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace", text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        log(f"Timeout ({timeout}s) sur {description}")
    except FileNotFoundError:
        log(f"Commande introuvable : {cmd[0]} ({description})")
    except Exception as e:
        log(f"Erreur {description} : {e}")
    return None


def check_ollama_models():
    """Liste les modèles Ollama et vérifie les MAJ disponibles (pull --dry-run)."""
    # 1. Lister les modèles installés
    res = _run_cmd(["ollama", "list"], timeout=30, description="ollama list")
    if not res or res.returncode != 0:
        log(f"Échec listage modèles : {res.stderr if res else 'timeout/err'}")
        return

    models = []
    for line in res.stdout.splitlines():
        line = line.strip()
        if not line or line.startswith("NAME"):
            continue
        # Format: "name:tag  size  modified"
        name = line.split()[0]
        if name:
            models.append(name)

    log(f"Modèles Ollama installés : {len(models)}")
    if not models:
        return

    # 2. Vérifier les MAJ avec --dry-run (ne télécharge pas)
    for model in models:
        res = _run_cmd(["ollama", "pull", "--dry-run", model], timeout=60, description=f"ollama pull --dry-run {model}")
        if not res:
            continue
        out = (res.stdout + res.stderr).lower()
        # Ollama affiche "up to date" ou "already exists" si pas de MAJ
        if "up to date" not in out and "already" not in out and "pulling" in out:
            log(f"MAJ disponible pour le modèle : {model}")


def check_git_apps():
    """Pull les MAJ du repo Gaia (si remote configuré et pas de modifications locales)."""
    git_dir = HERE / ".git"
    if not git_dir.exists():
        log("Pas de dépôt git détecté, skip git pull")
        return

    # Vérifier s'il y a des modifications locales non commitées
    res = _run_cmd(["git", "-C", str(HERE), "status", "--porcelain"], timeout=15, description="git status")
    if res and res.stdout.strip():
        log("Modifications locales détectées, git pull ignoré (--ff-only échouerait)")
        return

    res = _run_cmd(["git", "-C", str(HERE), "pull", "--ff-only"], timeout=60, description="git pull --ff-only")
    if not res:
        return
    if res.returncode != 0:
        log(f"git pull échoué (code {res.returncode}) : {res.stderr.strip()}")
        return
    if "Already up to date" not in res.stdout:
        log("MAJ apps Gaia via git pull")


def main():
    if not _acquire_lock():
        sys.exit(0)  # sortie propre, pas d'erreur

    log("Début vérification MAJ")
    try:
        check_ollama_models()
        check_git_apps()
    finally:
        _release_lock()
    log("Fin vérification MAJ")


if __name__ == "__main__":
    main()