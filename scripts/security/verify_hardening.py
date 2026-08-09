#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Volume 43 - Verification post-redemarrage du hardening SMB / RDP / IIS.

Objectif (docs/roadmap/volet-05-securite.md, Volume 43) : verifier que le
durcissement des protocoles legacy est TOUJOURS en place apres un reboot ou
un update Windows (criteres : 100 % persistant).

Ce script verifie, en lecture seule (Trust=0) :
  (a) SMBv1  : registre LanmanServer\\Parameters SMB1 = 0x0 (source de
               verite de l'audit Volume 41, meme convention) ;
  (b) SMB    : RequireSecuritySignature = 0x1 (signature obligatoire) et
               EncryptData = 0x1 (chiffrement SMB3 obligatoire) ;
  (c) RDP    : fDenyTSConnections = 0x1 sous Control\\Terminal Server
               (acces distant refuse) ;
  (d) IIS    : services W3SVC et WAS arretes (sc query) ET en demarrage
               Disabled (sc qc -> START_TYPE 4 DISABLED). Un service
               absent = fonctionnalite desinstallee = etat au moins aussi
               bon (comme l'audit Volume 41).

Normes Gaia :
- ZERO chemin / port / IP en dur : aucune adresse, aucun port, aucun
  chemin de fichier ; seules des cles de registre systeme documentees
  (meme convention que scripts/audit/audit_security.py).
- subprocess TOUJOURS via gc.run_cmd : text=True, encoding='utf-8',
  errors='replace' (jamais UnicodeDecodeError).
- Trust=0 : lecture seule, aucune commande d'ecriture, aucun admin requis.
- Rejouable : idempotent, ne modifie rien, timeouts courts.

Usage (depuis la racine du repo) ::

    python scripts/security/verify_hardening.py
    # -> "HARDENING POST-REBOOT: OK (6 checks)" + exit 0 si tout PASS,
    #    sinon exit 1

API : run(verbose=True) -> {"ok": bool, "checks": [{"check", "pass", "proof"}, ...]}
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Callable, Optional

# --- racine portable (aucun chemin en dur) ---
# scripts/security/verify_hardening.py -> parents[2] = racine du repo
ROOT = Path(__file__).resolve().parents[2]
for p in (str(ROOT), str(ROOT / "core")):
    if p not in sys.path:
        sys.path.insert(0, p)

import gaia_common as gc  # noqa: E402  (norme projet : import apres sys.path)

# --- Cles de registre systeme documentees (aucun chemin de fichier) ---------
_SMB_PARAMS = r"HKLM\SYSTEM\CurrentControlSet\Services\LanmanServer\Parameters"
_RDP_TS = r"HKLM\SYSTEM\CurrentControlSet\Control\Terminal Server"


def _check(name: str, fn: Callable[[], tuple[bool, str]], results: list[dict],
           verbose: bool) -> bool:
    """Execute un check ; capture toute exception en echec. Ne leve jamais."""
    try:
        passed, proof = fn()
    except Exception as e:  # noqa: BLE001 - la verification doit toujours s'afficher
        results.append({"check": name, "pass": False, "proof": f"exception : {e}"})
        if verbose:
            print(f"[FAIL] {name} — {e}")
        return False
    results.append({"check": name, "pass": bool(passed), "proof": proof})
    if verbose:
        print(f"[{'OK' if passed else 'FAIL'}]   {name}")
    return bool(passed)


def _reg_dword(key: str, value: str, expected_hex: str, label: str) -> tuple[bool, str]:
    """reg query d'une valeur DWORD -> (PASS si la valeur hex attendue est la).

    Meme convention que audit_security : on cherche la chaine hex (ex. "0x1")
    dans la sortie de reg query (locale FR ou EN, le format hex est stable).
    """
    r = gc.run_cmd(["reg", "query", key, "/v", value], timeout=10)
    out = (r.stdout or "") + (r.stderr or "")
    ok = expected_hex.lower() in out.lower()
    return ok, f"{label} : {out.strip()[:200]}"


def _check_smb1() -> tuple[bool, str]:
    return _reg_dword(_SMB_PARAMS, "SMB1", "0x0", "SMBv1 (LanmanServer SMB1)")


def _check_smb_signature() -> tuple[bool, str]:
    return _reg_dword(_SMB_PARAMS, "RequireSecuritySignature", "0x1",
                      "SMB RequireSecuritySignature")


def _check_smb_encrypt() -> tuple[bool, str]:
    return _reg_dword(_SMB_PARAMS, "EncryptData", "0x1", "SMB EncryptData")


def _check_rdp() -> tuple[bool, str]:
    return _reg_dword(_RDP_TS, "fDenyTSConnections", "0x1", "RDP fDenyTSConnections")


def _check_iis_service(service: str) -> tuple[bool, str]:
    """Service IIS : arrete (sc query) ET demarrage Disabled (sc qc).

    Service absent = fonctionnalite desinstallee = etat au moins aussi bon
    (meme regle que l'audit Volume 41 pour les services legacy).
    """
    q = gc.run_cmd(["sc", "query", service], timeout=10)
    qout = ((q.stdout or "") + (q.stderr or "")).upper()
    absent = ("N'EXISTE" in qout) or ("NOT EXIST" in qout) or ("DOES NOT EXIST" in qout)
    stopped = "STOPPED" in qout

    c = gc.run_cmd(["sc", "qc", service], timeout=10)
    cout = ((c.stdout or "") + (c.stderr or "")).upper()
    disabled = "DISABLED" in cout  # START_TYPE : 4  DISABLED

    if absent:
        return True, f"{service} absent (IIS desinstalle) -> etat au moins aussi bon"
    ok = stopped and disabled
    return (ok,
            f"sc query {service} : {'STOPPED' if stopped else qout.strip()[:80]} | "
            f"sc qc {service} : {'DISABLED' if disabled else cout.strip()[:80]}")


def run(verbose: bool = True) -> dict:
    """Verifie le hardening post-reboot -> {ok, checks:[{check, pass, proof}]}.

    Lecture seule, aucune modification du systeme. Ne leve jamais.
    """
    results: list[dict] = []

    if sys.platform != "win32":
        results.append({
            "check": "plateforme Windows requise",
            "pass": False,
            "proof": f"plateforme courante : {sys.platform}",
        })
        if verbose:
            print("[FAIL]   plateforme Windows requise")
        return {"ok": False, "checks": results}

    def check(name: str, fn: Callable[[], tuple[bool, str]]) -> None:
        _check(name, fn, results, verbose)

    check("SMBv1 desactive (registre SMB1=0)", _check_smb1)
    check("SMB RequireSecuritySignature=1", _check_smb_signature)
    check("SMB EncryptData=1", _check_smb_encrypt)
    check("RDP fDenyTSConnections=1", _check_rdp)
    check("IIS W3SVC arrete + Disabled",
          lambda: _check_iis_service("W3SVC"))
    check("IIS WAS arrete + Disabled",
          lambda: _check_iis_service("WAS"))

    return {"ok": all(c["pass"] for c in results), "checks": results}


def main(argv: Optional[list[str]] = None) -> int:
    """Point d'entree CLI : python scripts/security/verify_hardening.py."""
    res = run(verbose=True)
    print("")
    n = len(res["checks"])
    if res["ok"]:
        print(f"HARDENING POST-REBOOT: OK ({n} checks)")
        return 0
    print(f"HARDENING POST-REBOOT: FAIL ({n} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
