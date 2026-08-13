#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Volume 45 - Verification UAC & privileges (lecture seule, Trust=0).

Objectif (docs/roadmap/volet-05-securite.md, Volume 45) : verifier que la
politique UAC est conforme apres reboot ou update Windows ("elevation
maitrisee, jamais systematique"), et qu'aucun compte fantome ne siege dans
le groupe Administrateurs.

Ce script verifie, en lecture seule (aucune commande d'ecriture) :
  (a) EnableLUA=1                : UAC globalement actif ;
  (b) ConsentPromptBehaviorAdmin=5 : elevation jamais silencieuse (la valeur
      courante detectee par l'audit Volume 41 est 2 -> faille reelle) ;
  (c) FilterAdministratorToken=1 : le compte Administrateur integre recoit
      aussi un jeton filtre. TRADE-OFF : plus aucune elevation silencieuse
      meme pour le compte integre, mais les apps legacy lancees sous ce
      compte exigeant un jeton admin complet peuvent echouer (contournement :
      elevation explicite). Compte integre desactive ici -> impact nul.
  (d) Membres du groupe Administrateurs (net localgroup, locale FR puis EN) :
      LISTE les membres et leur statut (net user) ; PASS uniquement si le
      compte attendu est le SEUL actif (le compte integre desactive est
      accepte). Critere "0 compte fantome".

Normes Gaia :
- ZERO chemin / port / IP en dur : aucune adresse, aucun port, aucun chemin
  de fichier ; seule la cle de registre systeme documentee (meme convention
  que scripts/audit/audit_security.py). Le nom du groupe et le compte attendu
  sont des identifiants systeme documentes dans le Volume 45.
- subprocess TOUJOURS via gc.run_cmd : text=True, encoding='utf-8',
  errors='replace' (jamais UnicodeDecodeError).
- Trust=0 : lecture seule, aucune commande d'ecriture, aucun admin requis.
- Rejouable : idempotent, ne modifie rien, timeouts courts.

Usage (depuis la racine du repo) ::

    python scripts/security/verify_uac.py
    # -> "UAC VERIFY: OK (4 checks)" + exit 0 si tout PASS, sinon exit 1

API : run(verbose=True) -> {"ok": bool, "checks": [{"check", "pass", "proof"}, ...]}
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Callable, Optional

# --- racine portable (aucun chemin en dur) ---
# scripts/security/verify_uac.py -> parents[2] = racine du repo
ROOT = Path(__file__).resolve().parents[2]
for p in (str(ROOT), str(ROOT / "core")):
    if p not in sys.path:
        sys.path.insert(0, p)

import gaia_common as gc  # noqa: E402  (norme projet : import apres sys.path)

# --- Cle de registre systeme documentee (aucun chemin de fichier) -----------
_UAC_KEY = r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System"
# Groupe local : nom FR puis EN (locale independante), identifiant systeme.
_ADMIN_GROUPS = ("Administrateurs", "Administrators")
# Compte attendu comme SEUL admin actif (Volume 45 : "sangoku admin uniquement").
_EXPECTED_ADMIN = "sangoku"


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


def _list_admin_members() -> list[str]:
    """net localgroup (FR puis EN) -> noms des membres ; [] si introuvable."""
    for group in _ADMIN_GROUPS:
        r = gc.run_cmd(["net", "localgroup", group], timeout=10)
        if r.returncode != 0:
            continue
        out = (r.stdout or "") + (r.stderr or "")
        members: list[str] = []
        sep = False
        for line in out.splitlines():
            t = line.strip()
            if set(t) == {"-"}:
                sep = True
                continue
            if sep and t and not t.lower().startswith(("la commande", "the command")):
                members.append(t)
        if members:
            return members
    return []


def _member_status(name: str) -> Optional[bool]:
    """net user -> True=actif, False=desactive, None=statut introuvable."""
    r = gc.run_cmd(["net", "user", name], timeout=10)
    out = (r.stdout or "") + (r.stderr or "")
    for line in out.splitlines():
        low = line.lower()
        if "actif" in low or "active" in low:
            if "non" in low or "no" in low:
                return False
            if "oui" in low or "yes" in low:
                return True
            return None
    return None


def _check_admin_group() -> tuple[bool, str]:
    """Groupe Administrateurs : seul le compte attendu doit etre actif."""
    members = _list_admin_members()
    if not members:
        return False, "groupe Administrateurs introuvable (net localgroup)"
    statuses: list[str] = []
    ok = True
    for m in members:
        st = _member_status(m)
        if st is None:
            label = "statut inconnu"
            if m.lower() != _EXPECTED_ADMIN:
                ok = False
        elif st:
            label = "actif"
            if m.lower() != _EXPECTED_ADMIN:
                ok = False
        else:
            label = "desactive"
            if m.lower() == _EXPECTED_ADMIN:
                ok = False
        statuses.append(f"{m}({label})")
    proof = ("membres du groupe Administrateurs : " + ", ".join(statuses) +
             f" ; attendu : seul {_EXPECTED_ADMIN} actif (0 compte fantome)")
    return ok, proof


def run(verbose: bool = True) -> dict:
    """Verifie UAC + privileges -> {ok, checks:[{check, pass, proof}]}.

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

    check("UAC EnableLUA=1",
          lambda: _reg_dword(_UAC_KEY, "EnableLUA", "0x1", "EnableLUA"))
    check("UAC ConsentPromptBehaviorAdmin=5",
          lambda: _reg_dword(_UAC_KEY, "ConsentPromptBehaviorAdmin", "0x5",
                             "ConsentPromptBehaviorAdmin"))
    check("UAC FilterAdministratorToken=1",
          lambda: _reg_dword(_UAC_KEY, "FilterAdministratorToken", "0x1",
                             "FilterAdministratorToken"))
    check("groupe Administrateurs : seul sangoku actif (0 compte fantome)",
          _check_admin_group)

    return {"ok": all(c["pass"] for c in results), "checks": results}


def main(argv: Optional[list[str]] = None) -> int:
    """Point d'entree CLI : python scripts/security/verify_uac.py."""
    res = run(verbose=True)
    print("")
    n = len(res["checks"])
    if res["ok"]:
        print(f"UAC VERIFY: OK ({n} checks)")
        return 0
    print(f"UAC VERIFY: FAIL ({n} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
