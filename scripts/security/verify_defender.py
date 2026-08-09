#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Volume 46 - Verification Defender / AV unique (scripts/security/verify_defender.py).

Objectif (docs/roadmap/volet-05-securite.md, Volume 46) : un seul AV actif,
a jour. Ce script verifie, en lecture seule (Trust=0) :
  (a) mode       : AMRunningMode=Normal (Get-MpComputerStatus) -> Defender
                   est le moteur actif (un autre AV actif donnerait
                   Passive / SxS Passive) ;
  (b) signatures : AntivirusSignatureLastUpdated < 7 jours (168 h) ;
  (c) AV unique  : Get-CimInstance root/SecurityCenter2 AntiVirusProduct
                   -> exactement 1 produit, dont le nom contient
                   "defender" (productState brut en preuve).

Normes Gaia :
- ZERO chemin / port / IP en dur : aucune adresse, aucun chemin de
  fichier ; seules des classes WMI / cmdlets systeme documentees.
- subprocess TOUJOURS via gc.run_cmd : text=True, encoding='utf-8',
  errors='replace' (jamais UnicodeDecodeError).
- Trust=0 : lecture seule, aucune commande d'ecriture, aucun admin requis.
- Rejouable : idempotent, ne modifie rien, timeouts courts.

Usage (depuis la racine du repo) ::

    python scripts/security/verify_defender.py
    # -> "DEFENDER: OK (3 checks)" + exit 0 si tout PASS, sinon exit 1

API : run(verbose=True) -> {"ok": bool, "checks": [{"check", "pass", "proof"}, ...]}
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Callable, Optional

# --- racine portable (aucun chemin en dur) ---
# scripts/security/verify_defender.py -> parents[2] = racine du repo
ROOT = Path(__file__).resolve().parents[2]
for p in (str(ROOT), str(ROOT / "core")):
    if p not in sys.path:
        sys.path.insert(0, p)

import gaia_common as gc  # noqa: E402  (norme projet : import apres sys.path)

# --- seuils documentes (cf. roadmap Volume 46 : "signatures < 7 jours") ---
_SIGNATURE_MAX_AGE_H = 7 * 24  # 168 h

_PS = ["powershell", "-NoProfile", "-Command"]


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


def _check_mode() -> tuple[bool, str]:
    """(a) AMRunningMode=Normal -> Defender moteur actif."""
    r = gc.run_cmd(_PS + ["Get-MpComputerStatus | Select-Object -ExpandProperty AMRunningMode"],
                   timeout=30)
    mode = (r.stdout or "").strip()
    if mode.lower() == "normal":
        return True, f"AMRunningMode : {mode}"
    return False, f"AMRunningMode : {mode!r} (attendu Normal) rc={r.returncode}"


def _check_signatures() -> tuple[bool, str]:
    """(b) AntivirusSignatureLastUpdated < 7 jours (age en heures, calcule
    par PowerShell => independant de la locale)."""
    ps = ("$d=(Get-MpComputerStatus).AntivirusSignatureLastUpdated; "
          "if ($null -eq $d) { -1 } else { [int][math]::Round(((Get-Date)-$d).TotalHours) }")
    r = gc.run_cmd(_PS + [ps], timeout=30)
    raw = (r.stdout or "").strip()
    try:
        hours = float(raw)
    except ValueError:
        return False, f"age signatures illisible : {raw!r} (rc={r.returncode})"
    if hours < 0:
        return False, "AntivirusSignatureLastUpdated : jamais mise a jour ($null)"
    ok = hours < _SIGNATURE_MAX_AGE_H
    return ok, (f"AntivirusSignatureLastUpdated : age {hours:g} h "
                f"(critere < {_SIGNATURE_MAX_AGE_H} h)")


def _check_single_av() -> tuple[bool, str]:
    """(c) Un seul produit AV dans SecurityCenter2, et c'est Defender.

    productState est rapporte brut (champ non documente, varie selon les
    versions Windows) : le critere est le nombre de produits + le nom.
    """
    ps = ("Get-CimInstance -Namespace root/SecurityCenter2 -Class AntiVirusProduct "
          "| ForEach-Object { $_.displayName + '|' + $_.productState }")
    r = gc.run_cmd(_PS + [ps], timeout=30)
    out = (r.stdout or "").strip()
    avs: list[tuple[str, str]] = []
    for line in out.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split("|")
        if len(parts) == 2:
            avs.append((parts[0].strip(), parts[1].strip()))
    if not avs:
        return False, "aucun produit AV trouve dans SecurityCenter2"
    if len(avs) > 1:
        names = ", ".join(n for n, _ in avs)
        return False, f"{len(avs)} produits AV actifs : {names} (un seul attendu)"
    name, state = avs[0]
    ok = "defender" in name.lower()
    return ok, f"1 seul produit AV : {name} (productState={state})"


def run(verbose: bool = True) -> dict:
    """Verifie Defender / AV unique -> {ok, checks:[{check, pass, proof}]}.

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

    check("Defender : AMRunningMode=Normal", _check_mode)
    check("Defender : signatures < 7 jours", _check_signatures)
    check("AV tiers : un seul produit actif (Defender)", _check_single_av)

    return {"ok": all(c["pass"] for c in results), "checks": results}


def main(argv: Optional[list[str]] = None) -> int:
    """Point d'entree CLI : python scripts/security/verify_defender.py."""
    res = run(verbose=True)
    print("")
    n = len(res["checks"])
    if res["ok"]:
        print(f"DEFENDER: OK ({n} checks)")
        return 0
    print(f"DEFENDER: FAIL ({n} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
