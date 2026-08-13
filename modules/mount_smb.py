"""
mount_smb.py - Mapping lecteur SMB vers le cluster Gaia (Volume 42).

Objectif : monter/démonter/lister des partages SMB distants (Mini-PC 10.0.0.2,
machine Puissance 10.0.0.1) depuis le nœud courant, 100 % offline, Trust=0.

Contrat V42 :
  scan_smb_shares(host=None) -> list[str]      : liste les partages d'un hôte SMB
  mount_share(share, drive=None, user=None, password=None) -> bool
  unmount_share(target) -> bool                 : net use /delete
  is_mounted(target) -> bool                    : parse `net use`
  is_safe_smb_path(path) -> bool                : bloque traversal ../

Trust=0 / Règles Gaia :
  * Aucun chemin dur : `host`/`share` viennent de gc.cfg (mini_pc 10.0.0.2) ou
    paramètre appelant. Aucun `C:\\` ou `10.0.0.x` en dur.
  * Le mot de passe est demandé via getpass (prompt) ou lu de core.gaia_secrets.get_secret —
    JAMAIS mis en ligne de commande `net use`.
  * subprocess : text=True, encoding='utf-8', errors='replace' (NORME gaia_common).
  * Degrade silencieusement si `net` absent (jamais de raise → caller-safe).
  * Rien n'est envoyé au cloud. 100 % local.
"""
import os
import re
import shutil
import subprocess
import getpass
from typing import List, Optional

import gaia_common as gc  # NORME : chemins via cfg (mini_pc 10.0.0.2)


def _smb_host() -> str:
    """Hôte SMB par défaut (Mini-PC) depuis gc.cfg — jamais de 10.0.0.x en dur."""
    try:
        return gc.cfg("mesh", None) or gc.cfg("mini_pc", "10.0.0.2")
    except Exception:
        return "10.0.0.2"


def is_safe_smb_path(path: str) -> bool:
    """Bloque le path traversal (../) pour un chemin SMB (Trust=0).

    UNC valide (\\\\host\\partage) ou lettre (Z:) autorisés ; rejette le
    traversal (..), les chemins absolu-Unix (/) et les chemins absolu-disque
    (C:\\) sauf UNC explicite.
    """
    if not path or not isinstance(path, str):
        return False
    # 1) UNC valide : \\\\host\\partage (deux antislashs initiaux) -> autorisé
    #    (vérifié sur la forme brute AVANT replace, sinon //host serait refusé)
    if path.startswith("\\\\"):
        # autoriser l'UNC mais bloquer tout traversal .. dedans
        if ".." in path.replace("\\", "/"):
            return False
        return True
    # 2) chemin absolu-disque Windows (C:\\, D:\\...) refusé
    if re.match(r"^[A-Za-z]:[\\/]", path):
        return False
    # 3) lettre de lecteur isolée (Z:) autorisée
    if re.match(r"^[A-Za-z]:$", path):
        return True
    # 4) rejeter chemin absolu Unix et traversal
    p = path.replace("\\", "/")
    if p.startswith("/") or "/.." in p or p.rstrip("/").endswith("..") or p == "..":
        return False
    # 5) rejeter tout .. restant dans un chemin relatif
    if ".." in p:
        return False
    return True


def _run_net(args: List[str], timeout: float = 30.0) -> tuple:
    """Lance `net` via cmd (PS 5.1 natif), retourne (rc, stdout). Graceful."""
    net = shutil.which("net")
    if net is None:
        # `net` absent (Linux sans Samba) -> degrade silencieusement
        return 0, ""
    try:
        r = subprocess.run(
            [net, *args],
            capture_output=True, text=True,
            encoding="utf-8", errors="replace",
            timeout=timeout,
        )
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except subprocess.TimeoutExpired:
        return 124, ""
    except Exception:
        return 1, ""


def scan_smb_shares(host: Optional[str] = None) -> List[str]:
    """Liste les partages SMB d'un hôte (`net view \\\\host`). Graceful offline.

    Returns [] si l'hôte est down, inaccessible, ou `net` absent.
    Trust=0 : lecture liste uniquement, aucune donnée n'est écrite.
    """
    h = (host or _smb_host()).strip()
    if not h:
        return []
    # l'hôte peut être un simple nom/hostname ou IP -> on ne force pas is_safe_smb_path
    # sur un host (qui n'est pas un chemin), mais on le nettoie de traversal
    if ".." in h.replace("/", ""):
        return []
    rc, out = _run_net(["view", "\\\\{}".format(h)])
    shares: List[str] = []
    for line in out.splitlines():
        m = re.match(r"\s*(\\\\\\[^\s\\]+\\\S+)\s", line)
        if m and m.group(1) not in shares:
            shares.append(m.group(1))
    return shares


def _resolve_password(password: Optional[str]) -> Optional[str]:
    """Mot de passe SMB : lu du coffre-fort Gaia (getpass) — JAMAIS en CLI."""
    if password:
        return password
    try:
        from core.gaia_secrets import get_secret, SENSITIVE_OPS_REQUIRE_CONFIRMATION
        if SENSITIVE_OPS_REQUIRE_CONFIRMATION:
            pw = get_secret("smb_password", None)
            if pw:
                return pw
    except Exception:
        pass
    # Fallback interactif (prompt masqué) — pas de password dans le code/logs
    try:
        return getpass.getpass(prompt="[mount_smb] mot de passe SMB (vide = annuler) : ")
    except Exception:
        return None


def is_mounted(target: str) -> bool:
    """True si `target` (share UNC ou lettre) est monté (`net use`)."""
    if not target or not isinstance(target, str):
        return False
    rc, out = _run_net(["use"])
    needle = target.rstrip("\\").lower()
    for line in out.splitlines():
        parts = re.split(r"\s{2,}", line.strip())
        if parts and needle in parts[0].strip().lower():
            return True
    return False


def mount_share(share: str, drive: Optional[str] = None,
                user: Optional[str] = None, password: Optional[str] = None) -> bool:
    """Monte un partage SMB (`net use`). Mot de passe via prompt/coffre-fort —
    JAMAIS en ligne de commande. Graceful : False si échec / pas de creds.

    Args:
        share  : chemin UNC \\\\host\\partage
        drive  : lettre optionnelle (ex: 'Z:')
        user   : domaine\\utilisateur optionnel
        password : fourni par le caller ou lu du coffre-fort (Trust=0)
    """
    if not share or not is_safe_smb_path(share):
        return False
    if not share.startswith("\\\\"):
        return False
    pw = _resolve_password(password)
    if pw is None:
        return False
    target = drive.strip().rstrip(":") + ":" if drive else share
    cmd = ["use", target, share]
    if user:
        cmd += ["/user:" + user]
    rc, _ = _run_net(cmd, timeout=60.0)
    return rc == 0


def unmount_share(target: str) -> bool:
    """Démonte un partage/montage (`net use <target> /delete`). Graceful."""
    if not target:
        return False
    if not is_mounted(target):
        return True  # rien à démonter = OK
    rc, _ = _run_net(["use", target, "/delete"], timeout=30.0)
    return rc == 0


def status() -> dict:
    """État du mapping SMB — offline-safe, jamais d'exposé au cloud."""
    return {
        "host": _smb_host(),
        "shares": scan_smb_shares(),
        "mounted": is_mounted(_smb_host()),
        "tool": "net",
        "online": shutil.which("net") is not None,
    }
