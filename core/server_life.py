"""core/server_life.py — cycle de vie du serveur local (supervisor.py :8001).

But : quitter l'app ne doit PLUS laisser de serveur / log ouvert. On garde le PID
du sous-process serveur dans un module partage, et `stop_server()` le termine.

- start_server() : lance supervisor.py (venv Gaia, PYTHONPATH vide) si le port libre.
- stop_server()  : tue proprement le PID enregistre (taskkill /T /F) -> sig + exit clean.
- get_pid()      : PID courant (None si jamais lance ici).
- is_up(host,port): True si le port repond (sert a skip si deja up via start_gaia.bat).

Important : si le port etait deja up (serveur lance par start_gaia.bat, PAS par
cette app), on ne garde AUCUN PID -> stop_server() ne touche pas a ce serveur externe.
"""
import os
import socket
import subprocess
from pathlib import Path

_PID = None


def _module():
    import gaia_common as gc
    return gc


def server_up(host: str, port: int, timeout: float = 0.4) -> bool:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        s.close()


def get_pid():
    return _PID


def ensure_server():
    """Lance le serveur local (supervisor.py) si :8001 ne repond pas.

    Garde le PID pour un arret propre a la fermeture. PYTHONPATH vide pour
    ne pas fuiter le venv Hermes (tokenizers 0.23.1 parasite)."""
    global _PID
    gc = _module()
    host = gc.cfg("server_host", "127.0.0.1")
    port = gc.cfg("server_port", 8001)
    if server_up(host, port):
        _PID = None  # serveur externe (start_gaia.bat) -> on ne le gere pas
        return
    here = Path(__file__).resolve().parent.parent  # repo root
    # Venv serveur RESOLU via config/GAIA_BASE (norme Gaia : aucun chemin en dur).
    # Priorite : env GAIA_BASE -> gc.cfg("base") -> gc.cfg("gaia_base") -> SystemDrive\Gaia
    base = (os.environ.get("GAIA_BASE")
            or gc.cfg("base") or gc.cfg("gaia_base")
            or str(Path(os.environ.get("SystemDrive", "C:")) / "Gaia"))
    py = next((c for c in [
        Path(base) / ".venv" / "Scripts" / "python.exe",
        here / ".venv" / "Scripts" / "python.exe",
        Path(os.sys.executable),
    ] if c.exists()), None)
    if not py:
        print("[server_life] aucun python de serveur trouve -> peripheriques morts")
        return
    repo_path = gc.cfg("repo_path", "")
    srv = None
    for base in (Path(repo_path) if repo_path else Path(), here.parent, here, Path.cwd()):
        cand = base / "supervisor.py"
        if cand.exists():
            srv = cand
            break
    if srv is None:
        print("[server_life] supervisor.py introuvable (repo_path vide/invalide dans gaia.json)")
        return
    try:
        env = dict(os.environ)
        env.pop("PYTHONPATH", None)
        proc = subprocess.Popen(
            [str(py), str(srv)],
            cwd=str(srv.parent),
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            env=env,
            creationflags=subprocess.CREATE_NEW_CONSOLE,
        )
        _PID = proc.pid
        print(f"[server_life] serveur lance via PID {proc.pid} ({py.name})")
    except Exception as e:
        print(f"[server_life] echec lancement: {e}")


def stop_server():
    """Arrete proprement le serveur lance par ensure_server (fermeture app).

    Ne fait RIEN si le serveur est externe (start_gaia.bat) : on ne tue pas
    un process que l'on n'a pas demarre."""
    global _PID
    if _PID is None:
        return False
    pid = _PID
    try:
        subprocess.run(
            ["taskkill", "/PID", str(pid), "/T", "/F"],
            capture_output=True, encoding="utf-8", errors="replace", timeout=5,
        )
        print(f"[server_life] serveur PID {pid} arrete (taskkill).")
    except Exception as e:
        print(f"[server_life] erreur arret serveur: {e}")
    finally:
        _PID = None
    return True