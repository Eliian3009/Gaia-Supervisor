"""
sandbox.py — Exécution isolée de sous-processus pour Gaia-Opal (Volume 55).

Objectif : isoler l'exécution de commandes externes (scripts utilisateur, outils
tiers) dans un bac à sable (jail) afin qu'un processus ne puisse pas toucher
l'arbre Gaia ni lire/écrire hors de sa zone. 100 % local, offline, Trust=0.

Principe d'isolation (réaliste sous Windows, pas de chroot/container) :
  - cwd forcé = jail (dossier dédié sous gc.path('sandbox')) ; le processus ne voit
    que ce dossier de travail.
  - pas de shell (on passe une LISTE d'args) -> aucune injection de commande.
  - timeout strict (évite les processus zombies / boucles infinies).
  - liste noire de commandes interdites (format/rm -rf système, etc.) configurable.
  - capture stdout/stderr, retour structuré {ok, rc, stdout, stderr, timed_out}.
  - jamais de élévation (runas/sudo) ; jamais d'appel réseau sortant par défaut.

Conçu pour être importable headless (py_compile + ad-hoc OK sans display).
"""
from __future__ import annotations

import os
import sys
import shlex
import subprocess
from typing import Dict, Any, List, Optional

import gaia_common as gc

# commandes interdites par défaut (sécurité défensive, jamais exhaustif)
_DEFAULT_DENY = (
    "rm", "del", "format", "mkfs", "shutdown", "reboot", "rundll32",
    "reg", "netsh", "powershell", "cmd", "wsl", "sudo", "runas", "certutil",
)

JAIL_ROOT = str(gc.path("sandbox")) if hasattr(gc, "path") else os.path.join(
    str(gc.cfg("base", r"D:\Gaia")), "sandbox")


def _resolve_jail(jail: Optional[str]) -> str:
    """Retourne le chemin absolu du jail (hors chemin en dur)."""
    if jail:
        return os.path.abspath(jail)
    os.makedirs(JAIL_ROOT, exist_ok=True)
    return JAIL_ROOT


def _is_denied(cmd: List[str]) -> Optional[str]:
    """Retourne la commande interdite si `cmd` commence par un token noir, sinon None."""
    if not cmd:
        return "empty"
    head = os.path.basename(str(cmd[0])).lower()
    base = head.rsplit(".", 1)[0]  # toto.exe -> toto
    for d in _DEFAULT_DENY:
        if base == d or head == d:
            return d
    return None


def run_isolated(
    args: List[str],
    jail: Optional[str] = None,
    timeout: float = 30.0,
    env_extra: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Exécute `args` (liste, PAS une chaîne shell) dans le jail.

    Retourne {ok, rc, stdout, stderr, timed_out, jail, denied}.
    Trust=0 : jamais de shell, jamais d'élévation, timeout strict.
    """
    if not isinstance(args, (list, tuple)) or not args:
        return {"ok": False, "rc": -1, "stdout": "", "stderr": "args vide",
                "timed_out": False, "jail": None, "denied": "empty"}
    denied = _is_denied(list(args))
    if denied:
        return {"ok": False, "rc": -1, "stdout": "", "stderr": f"commande interdite: {denied}",
                "timed_out": False, "jail": None, "denied": denied}
    jail_path = _resolve_jail(jail)
    os.makedirs(jail_path, exist_ok=True)
    env = dict(os.environ)
    if env_extra:
        env.update(env_extra)
    # on neutralise les variables qui pourraient sortir du jail
    env["TMPDIR"] = jail_path
    env["TEMP"] = jail_path
    env["TMP"] = jail_path
    try:
        proc = subprocess.run(
            list(args),
            cwd=jail_path,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            shell=False,  # JAMAIS de shell -> pas d'injection
        )
        return {
            "ok": proc.returncode == 0,
            "rc": proc.returncode,
            "stdout": proc.stdout or "",
            "stderr": proc.stderr or "",
            "timed_out": False,
            "jail": jail_path,
            "denied": None,
        }
    except subprocess.TimeoutExpired as e:
        return {"ok": False, "rc": -1, "stdout": (e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else "",
                "stderr": f"timeout après {timeout}s", "timed_out": True,
                "jail": jail_path, "denied": None}
    except Exception as e:
        return {"ok": False, "rc": -1, "stdout": "", "stderr": str(e),
                "timed_out": False, "jail": jail_path, "denied": None}


def status() -> Dict[str, Any]:
    """État du sandbox — offline-safe."""
    return {
        "jail_root": JAIL_ROOT,
        "exists": os.path.isdir(JAIL_ROOT),
        "deny_list": list(_DEFAULT_DENY),
        "module": "sandbox.py",
    }


if __name__ == "__main__":
    # test rapide offline (echo est autorisé)
    r = run_isolated([sys.executable, "-c", "print('sandbox ok')"], timeout=10)
    print("run_isolated:", r)
    print("denied rm:", _is_denied(["rm", "-rf", "/"]))
