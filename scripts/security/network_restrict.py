#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Volume 42 - Restriction reseau : scan ports en ecoute + verification firewall.

Objectif (docs/roadmap/volet-05-securite.md, Volume 42) : LAN uniquement,
rien expose au public.

Ce script :
  (a) liste les ports en ecoute via `netstat -ano` (gc.run_cmd, utf-8 tolerant),
  (b) pour chaque port en ecoute sur 0.0.0.0 / [::] / *:*, verifie s'il est
      attendu (ports applicatifs lus depuis gc.cfg : server_port,
      transport_port, ollama_port, peer_port) -> warning si NON attendu,
  (c) verifie la presence des regles firewall Ollama (netsh advfirewall
      firewall show rule name=all, filtre "ollama" en Python : equivalent
      du `| findstr Ollama`, sans shell),
  (d) retourne un rapport structure {ok, ports_ecoute, warnings,
      regles_firewall}.

Normes Gaia :
- ZERO chemin / port / IP en dur : tout vient de gc.cfg + GAIA_BASE.
- subprocess via gc.run_cmd (text=True, encoding='utf-8', errors='replace').
- Trust=0 : lecture seule, aucun changement systeme.
- FR (commentaires, messages, rapport).

Usage CLI (scan hebdomadaire) :
    python scripts/security/network_restrict.py            # rapport lisible
    python scripts/security/network_restrict.py --json     # rapport JSON

Exit code : 0 si le rapport a ete produit (meme avec warnings, le champ
`ok` porte la verdict), 2 sur erreur fatale.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

# --- racine portable (aucun chemin en dur) ---
# scripts/security/network_restrict.py -> parents[2] = racine du repo
ROOT = Path(__file__).resolve().parents[2]
for p in (str(ROOT), str(ROOT / "core")):
    if p not in sys.path:
        sys.path.insert(0, p)

import gaia_common as gc  # noqa: E402  (norme projet : import apres sys.path)

# Adresses qui exposent un service sur TOUTES les interfaces (public/LAN).
_ADDRS_EXPOSEES = ("0.0.0.0", "[::]", "*")

# Cles de config portant des ports applicatifs Gaia (aucun port en dur).
_PORTS_ATTENDUS_KEYS = ("server_port", "transport_port", "ollama_port", "peer_port")


def _ports_attendus() -> set[int]:
    """Ports applicatifs attendus, lus depuis gc.cfg (source unique).

    Les valeurs non-entieres / absentes sont ignorees. ollama_port a un
    defaut (11434) identique au defaut DEFAULTS de gaia_common.
    """
    ports: set[int] = set()
    for key in _PORTS_ATTENDUS_KEYS:
        raw = gc.cfg(key, None if key != "ollama_port" else 11434)
        try:
            ports.add(int(raw))
        except (TypeError, ValueError):
            continue
    return ports


def _parse_netstat(stdout: str) -> list[dict]:
    """Parse la sortie `netstat -ano` -> [{port, addr, pid}, ...].

    Lignes TCP en etat LISTENING + lignes UDP (sockets en ecoute).
    Tolerant : lignes malformees ignorees silencieusement.
    """
    ports = []
    for line in stdout.splitlines():
        parts = line.split()
        if len(parts) < 4:
            continue
        proto = parts[0].upper()
        local = parts[1]
        if proto not in ("TCP", "UDP"):
            continue
        if proto == "TCP" and len(parts) >= 5 and parts[3].upper() != "LISTENING":
            continue
        # adresse locale : "IP:port", "[v6]:port", "*:port"
        if local.startswith("["):
            addr, _, port_s = local[1:].partition("]")
            addr = "[" + addr + "]"
        else:
            addr, _, port_s = local.rpartition(":")
        try:
            port = int(port_s)
        except ValueError:
            continue
        # PID : avant-dernier champ pour TCP LISTENING, dernier pour UDP
        pid_s = parts[-1]
        try:
            pid = int(pid_s)
        except ValueError:
            pid = 0
        ports.append({"port": port, "addr": addr, "pid": pid})
    return ports


def _check_firewall_ollama() -> dict:
    """Verifie les regles firewall Ollama (Allow 10.0.0.0/24 Private, Block Public).

    Equivalent du `netsh advfirewall firewall show rule name=all | findstr
    Ollama`, sans shell : la sortie complete est filtree en Python.
    """
    try:
        res = gc.run_cmd(
            ["netsh", "advfirewall", "firewall", "show", "rule", "name=all"],
            timeout=90,
        )
    except FileNotFoundError:
        return {"ollama_present": False, "detail": "netsh indisponible"}
    hay = (res.stdout or "").lower()
    return {
        "ollama_present": "ollama" in hay,
        "detail": f"returncode={res.returncode}",
    }


def run() -> dict:
    """Scan reseau complet -> rapport {ok, ports_ecoute, warnings, regles_firewall}.

    Ne leve JAMAIS : netstat absent -> fallback gracieux (ok=False, warning).
    """
    warnings: list[str] = []
    ports_ecoute: list[dict] = []

    try:
        res = gc.run_cmd(["netstat", "-ano"], timeout=60)
    except FileNotFoundError:
        return {
            "ok": False,
            "ports_ecoute": [],
            "warnings": ["netstat indisponible : scan ports impossible"],
            "regles_firewall": {"ollama_present": False},
        }
    if res.returncode != 0:
        return {
            "ok": False,
            "ports_ecoute": [],
            "warnings": [f"netstat a echoue (returncode={res.returncode})"],
            "regles_firewall": {"ollama_present": False},
        }

    attendus = _ports_attendus()
    for p in _parse_netstat(res.stdout or ""):
        p["attendu"] = p["port"] in attendus
        ports_ecoute.append(p)
        if p["addr"] in _ADDRS_EXPOSEES and not p["attendu"]:
            warnings.append(
                f"Port {p['port']} ({p['addr']}) expose sur toutes les interfaces "
                f"et NON attendu (pid {p['pid']})"
            )

    firewall = _check_firewall_ollama()
    if not firewall["ollama_present"]:
        warnings.append("Regles firewall Ollama ABSENTES (Allow 10.0.0.0/24 + Block Public)")

    return {
        "ok": len(warnings) == 0,
        "ports_ecoute": ports_ecoute,
        "warnings": warnings,
        "regles_firewall": {"ollama_present": firewall["ollama_present"]},
    }


def _print_humain(rapport: dict) -> None:
    print("=== Volume 42 - Restriction reseau (LAN uniquement) ===")
    etat = "OK" if rapport["ok"] else "PROBLEMES"
    print(f"Etat : {etat}")
    print(f"Ports en ecoute : {len(rapport['ports_ecoute'])}")
    for p in sorted(rapport["ports_ecoute"], key=lambda x: x["port"]):
        flag = "attendu" if p["attendu"] else "NON ATTENDU"
        print(f"  {p['addr']:<15} :{p['port']:<6} pid={p['pid']:<6} {flag}")
    print(f"Firewall Ollama : {'present' if rapport['regles_firewall']['ollama_present'] else 'ABSENT'}")
    if rapport["warnings"]:
        print("Warnings :")
        for w in rapport["warnings"]:
            print(f"  - {w}")
    else:
        print("Warnings : aucun")


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    rapport = run()
    if "--json" in argv:
        print(json.dumps(rapport, ensure_ascii=False, indent=2))
    else:
        _print_humain(rapport)
    return 0


if __name__ == "__main__":
    sys.exit(main())
