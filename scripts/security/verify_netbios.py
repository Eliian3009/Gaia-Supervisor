#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Volume 44 - Verification LLMNR / NetBIOS / mDNS (lecture seule, Trust=0).

Objectif (docs/roadmap/volet-05-securite.md, Volume 44) : s'assurer que les
vecteurs d'empoisonnement LLMNR / NetBIOS / mDNS sont desactives.

Ce script :
  (a) verifie LLMNR EnableMulticast=0 (reg query) : cle de politique
      HKLM\SOFTWARE\Policies\Microsoft\Windows NT\DNSClient (posee par
      scripts/security/disable_llmnr.ps1) OU cle service
      DNSCache\Parameters (etat anterieur applique a la main),
  (b) verifie NetBIOS over TCP/IP desactive sur CHAQUE interface IP-enabled :
      WMI en lecture seule -> GUID, puis reg query EnableNetbios sous
      Tcpip\Parameters\Interfaces\<GUID> ; repli sans WMI : enumeration
      des GUID via reg query,
  (c) verifie que nbtstat -n ne montre aucune session / nom NetBIOS actif,
  (d) evalue mDNS/Bonjour : service mDNSResponder absent ou arrete = OK.

Normes Gaia :
- ZERO chemin / port / IP en dur : tout passe par gaia_common (gc.run_cmd,
  text=True, encoding utf-8, errors replace) + GAIA_BASE ; les cles de
  registre sont le SUJET du script (comme audit_security.py).
- Trust=0 : lecture seule, aucun changement systeme.
- FR (rapport, messages).

Usage CLI :
    python scripts/security/verify_netbios.py         # rapport lisible
    python scripts/security/verify_netbios.py --json  # rapport JSON

Exit code : 0 = toutes les verifications passent, 1 = au moins un echec
(le rapport structure {ok, checks} est toujours produit).
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

# --- racine portable (aucun chemin en dur) ---
# scripts/security/verify_netbios.py -> parents[2] = racine du repo
ROOT = Path(__file__).resolve().parents[2]
for p in (str(ROOT), str(ROOT / "core")):
    if p not in sys.path:
        sys.path.insert(0, p)

import gaia_common as gc  # noqa: E402  (norme projet : import apres sys.path)

# Cles de registre (sujet du script, pas des "chemins en dur").
_LLMNR_POLICY_KEY = r"HKLM\SOFTWARE\Policies\Microsoft\Windows NT\DNSClient"
_LLMNR_SERVICE_KEY = r"HKLM\SYSTEM\CurrentControlSet\Services\DNSCache\Parameters"
_NBT_IFACES_KEY = r"HKLM\SYSTEM\CurrentControlSet\Services\Tcpip\Parameters\Interfaces"

# Lecture WMI read-only : Description|SettingID(GUID)|TcpipNetbiosOptions
_WMI_QUERY = (
    "Get-WmiObject Win32_NetworkAdapterConfiguration | "
    "Where-Object { $_.IPEnabled } | "
    "ForEach-Object { \"$($_.Description)|$($_.SettingID)|$($_.TcpipNetbiosOptions)\" }"
)

# Une entree de table NetBIOS (nbtstat -n) contient un type entre < >, ex: <00>.
_RE_NAME_ENTRY = re.compile(r"<\d\d>")


def _run(cmd: list[str], timeout: int = 30):
    """gc.run_cmd avec fallback gracieux si le binaire est absent.

    Retourne (CompletedProcess|None, erreur|None). Ne leve jamais.
    """
    try:
        return gc.run_cmd(cmd, timeout=timeout), None
    except FileNotFoundError:
        return None, f"commande indisponible : {cmd[0]}"


def _reg_value(key: str, value_name: str) -> tuple[bool, str | None]:
    """Valeur DWORD via `reg query` -> (trouvee: bool, raw: str|None)."""
    res, err = _run(["reg", "query", key, "/v", value_name], timeout=15)
    if err or res is None or res.returncode != 0:
        return False, None
    out = (res.stdout or "") + (res.stderr or "")
    for line in out.splitlines():
        if value_name in line and "REG_" in line.upper():
            parts = line.split()
            if parts:
                return True, parts[-1]
    return False, None


# --- (a) LLMNR ----------------------------------------------------------------
def _llmnr_check() -> tuple[bool, str]:
    """EnableMulticast=0 sur la cle politique OU la cle service."""
    loc = []
    ok = False
    for label, key in (("politique", _LLMNR_POLICY_KEY),
                       ("service", _LLMNR_SERVICE_KEY)):
        found, raw = _reg_value(key, "EnableMulticast")
        if found and raw is not None and raw.lower() in ("0x0", "0"):
            loc.append(f"{label} : {raw}")
            ok = True
        elif found:
            loc.append(f"{label} : {raw} (NON desactive)")
        else:
            loc.append(f"{label} : valeur absente")
    return ok, "LLMNR EnableMulticast=0 -> " + " ; ".join(loc)


# --- (b) NetBIOS par interface ------------------------------------------------
def _wmi_ip_enabled() -> list[dict]:
    """Interfaces IP-enabled via WMI (lecture seule) -> [{desc, guid, opt}]."""
    res, err = _run(["powershell", "-NoProfile", "-NonInteractive",
                     "-Command", _WMI_QUERY], timeout=30)
    if err or res is None or res.returncode != 0:
        return []
    out = []
    for line in (res.stdout or "").splitlines():
        parts = line.split("|")
        if len(parts) == 3:
            out.append({"desc": parts[0].strip(),
                        "guid": parts[1].strip(),
                        "opt": parts[2].strip()})
    return out


def _reg_iface_guids() -> list[str]:
    """Repli sans WMI : GUID des interfaces via `reg query` sur Interfaces."""
    res, err = _run(["reg", "query", _NBT_IFACES_KEY], timeout=15)
    if err or res is None or res.returncode != 0:
        return []
    guids = []
    for line in (res.stdout or "").splitlines():
        line = line.strip()
        if line.upper().startswith("HKEY_LOCAL_MACHINE") and "Interfaces\\{" in line:
            guids.append(line.rpartition("\\")[2])
    return guids


def _netbios_check() -> tuple[bool, str]:
    """NetBIOS desactive sur chaque interface IP-enabled (reg + WMI)."""
    ifaces = _wmi_ip_enabled()
    methode = "wmi"
    if not ifaces:
        guids = _reg_iface_guids()
        methode = "reg (wmi indisponible)"
        ifaces = [{"desc": g, "guid": g, "opt": ""} for g in guids]
    if not ifaces:
        return False, "aucune interface IP-enabled trouvee (WMI et reg indisponibles)"
    details = []
    ok_all = True
    for iface in ifaces:
        found, raw = _reg_value(_NBT_IFACES_KEY + "\\" + iface["guid"],
                                "EnableNetbios")
        reg_off = found and raw is not None and raw.lower() in ("0x2", "2")
        wmi_off = iface["opt"] == "2"
        passed = reg_off or wmi_off
        if not passed:
            ok_all = False
        details.append(
            f"{iface['desc']} : reg EnableNetbios={raw if found else 'absente'}, "
            f"wmi TcpipNetbiosOptions={iface['opt'] or 'n/a'} "
            f"-> {'OK' if passed else 'ACTIF'}"
        )
    return ok_all, f"NetBIOS off par interface ({methode}) : " + " | ".join(details)


# --- (c) nbtstat -n -----------------------------------------------------------
def _nbtstat_check() -> tuple[bool, str]:
    """Aucun nom/session NetBIOS actif (nbtstat -n)."""
    res, err = _run(["nbtstat", "-n"], timeout=30)
    if err or res is None:
        return False, f"nbtstat indisponible : {err}"
    out = (res.stdout or "") + (res.stderr or "")
    entries = [ln for ln in out.splitlines() if _RE_NAME_ENTRY.search(ln)]
    if entries:
        noms = sorted({ln.split()[0] for ln in entries if ln.split()})
        return False, (f"{len(entries)} nom(s) NetBIOS enregistre(s) : "
                       f"{', '.join(noms)}")
    return True, "nbtstat -n : aucun nom/session NetBIOS actif"


# --- (d) mDNS / Bonjour -------------------------------------------------------
def _bonjour_check() -> tuple[bool, str]:
    """Service mDNSResponder (Bonjour) absent ou arrete."""
    res, err = _run(["sc", "query", "mDNSResponder"], timeout=15)
    if err or res is None:
        return False, f"sc indisponible : {err}"
    out = ((res.stdout or "") + (res.stderr or "")).upper()
    if "RUNNING" in out:
        return False, "service mDNSResponder (Bonjour) ACTIF"
    return True, "service mDNSResponder (Bonjour) absent ou arrete"


# --- rapport ------------------------------------------------------------------
def run() -> dict:
    """Verification complete -> {ok, checks: [{check, pass, proof}]}.

    Ne leve jamais (fallback gracieux sur chaque commande externe).
    """
    checks = []
    for label, fn in (
        ("LLMNR EnableMulticast=0 (reg query)", _llmnr_check),
        ("NetBIOS off sur chaque interface IP-enabled", _netbios_check),
        ("nbtstat -n : aucune session active", _nbtstat_check),
        ("mDNS/Bonjour : service inactif ou absent", _bonjour_check),
    ):
        passed, proof = fn()
        checks.append({"check": label, "pass": passed, "proof": proof})
    return {"ok": all(c["pass"] for c in checks), "checks": checks}


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    rapport = run()
    if "--json" in argv:
        print(json.dumps(rapport, ensure_ascii=False, indent=2))
    else:
        print("=== Volume 44 - Verification LLMNR / NetBIOS / mDNS ===")
        etat = "OK" if rapport["ok"] else "PROBLEMES"
        print(f"Etat : {etat}")
        for c in rapport["checks"]:
            flag = "OK" if c["pass"] else "FAIL"
            print(f"[{flag}] {c['check']}")
            print(f"      {c['proof']}")
    return 0 if rapport["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
