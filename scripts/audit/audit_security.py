"""scripts/audit/audit_security.py — Volume 41 : audit de sécurité rejouable.

Checklist réutilisable (< 2 min) vérifiant l'état de sécurité du poste après
chaque évolution (voir docs/roadmap/volet-05-securite.md, Volume 41) :

  (a) ports       : netstat -> uniquement les ports attendus (gc.cfg
                    server_port / transport_port / ollama) + baseline OS ;
  (b) services    : IIS (W3SVC/WAS) et RDP (TermService) stoppés,
                    SMBv1 désactivé (registre SMB1=0) ;
  (c) firewall    : règles Ollama présentes (netsh advfirewall) ;
  (d) registre    : LLMNR EnableMulticast=0, UAC EnableLUA=1,
                    ConsentPromptBehaviorAdmin=5 ;
  (e) Defender    : AMRunningMode=Normal.

Normes :
- zéro chemin/port/IP en dur : les ports attendus viennent de gc.cfg
  (défauts documentés : server_port 8001, transport_port 8701,
  ollama_port 11434 — cf. DEFAULTS core/gaia_common.py et
  config/gaia.json.example) ;
- subprocess TOUJOURS via gc.run_cmd : text=True, encoding='utf-8',
  errors='replace' (jamais UnicodeDecodeError) ;
- Trust=0 : lecture seule, aucune commande d'écriture, aucun admin requis ;
- rejouable : idempotent, ne modifie rien, < 2 min (timeouts courts).

Usage (depuis la racine du repo) ::

    python scripts/audit/audit_security.py
    # -> "AUDIT SÉCURITÉ: OK (10 checks)" + exit 0 si tout PASS, sinon exit 1

API : run(verbose=True) -> {"ok": bool, "checks": [{"check", "pass", "proof"}, ...]}
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Callable, Optional

HERE = Path(__file__).resolve().parent      # scripts/audit/
ROOT = HERE.parent.parent                   # racine du repo


def _ensure_paths() -> None:
    """Injette la racine + core/ dans sys.path (exécution standalone)."""
    for d in (str(ROOT), str(ROOT / "core")):
        if d not in sys.path:
            sys.path.insert(0, d)


_ensure_paths()

from core import gaia_common as gc  # noqa: E402 — après _ensure_paths()

# ---------------------------------------------------------------------------
# Baseline OS documentée — bruit Windows légitime, distinct des ports
# applicatifs (ceux-ci viennent UNIQUEMENT de gc.cfg, voir _expected_ports).
# ---------------------------------------------------------------------------
# 135           : RPC Endpoint Mapper (obligatoire Windows)
# 445           : SMB signé/chiffré (SMBv1 désactivé — voir check SMB1)
# 7680          : Windows Update Delivery Optimization
# 49152-65535   : plage officielle des ports dynamiques RPC (Microsoft)
SYSTEM_PORTS: set[int] = {135, 445, 7680}
DYNAMIC_RPC_MIN = 49152


def _expected_ports() -> set[int]:
    """Ports applicatifs attendus — UNIQUEMENT depuis gc.cfg.

    Défauts documentés (aucun littéral ailleurs) : server_port 8001,
    transport_port 8701, port Ollama 11434 (via ollama_host_port, NORME
    33dbaa8 : une seule source pour le port Ollama).
    """
    server = int(gc.cfg("server_port", 8001))
    transport = int(gc.cfg("transport_port", 8701))
    _, ollama = gc.ollama_host_port()
    return {server, transport, ollama}


def _check(name: str, fn: Callable[[], tuple[bool, str]], results: list[dict],
           verbose: bool) -> bool:
    """Exécute un check ; capture toute exception en échec. Ne lève jamais."""
    try:
        passed, proof = fn()
    except Exception as e:  # noqa: BLE001 — l'audit doit toujours s'afficher
        results.append({"check": name, "pass": False, "proof": f"exception : {e}"})
        if verbose:
            print(f"[FAIL] {name} — {e}")
        return False
    results.append({"check": name, "pass": bool(passed), "proof": proof})
    if verbose:
        print(f"[{'OK' if passed else 'FAIL'}]   {name}")
    return bool(passed)


# --- (a) Ports : uniquement les ports attendus (netstat) -------------------
def _check_ports() -> tuple[bool, str]:
    r = gc.run_cmd(["netstat", "-ano", "-p", "tcp"], timeout=15)
    expected = _expected_ports()
    allowed = SYSTEM_PORTS | set(range(DYNAMIC_RPC_MIN, 65536))
    listeners: set[int] = set()
    for line in (r.stdout or "").splitlines():
        parts = line.split()
        if len(parts) >= 4 and any(p.upper() == "LISTENING" for p in parts):
            try:
                port = int(parts[1].rsplit(":", 1)[-1])
            except ValueError:
                continue
            listeners.add(port)
    unexpected = sorted(p for p in listeners if p not in expected and p not in allowed)
    proof = (f"ports en écoute ({len(listeners)}) : {sorted(listeners)} ; "
             f"attendus (gc.cfg) : {sorted(expected)}")
    if unexpected:
        return False, proof + f" ; INATTENDUS : {unexpected}"
    return True, proof


# --- (b) Services legacy ----------------------------------------------------
def _check_service_stopped(service: str) -> tuple[bool, str]:
    r = gc.run_cmd(["sc", "query", service], timeout=10)
    out = ((r.stdout or "") + (r.stderr or "")).upper()
    stopped = "STOPPED" in out
    absent = ("N'EXISTE" in out) or ("NOT EXIST" in out) or ("DOES NOT EXIST" in out)
    # Service absent = fonctionnalité désinstallée = état au moins aussi bon
    ok = stopped or absent
    return ok, f"sc query {service} -> {out.strip()[:200]}"


def _check_smb1() -> tuple[bool, str]:
    # Source de vérité = registre SMB1=0 (preuve du hardening Volume 43).
    # sc query mrxsmb10 en preuve complémentaire (le driver peut rester
    # chargé alors que le protocole est désactivé -> pas un critère).
    r = gc.run_cmd(["reg", "query",
                    r"HKLM\SYSTEM\CurrentControlSet\Services\LanmanServer\Parameters",
                    "/v", "SMB1"], timeout=10)
    out = (r.stdout or "") + (r.stderr or "")
    q = gc.run_cmd(["sc", "query", "mrxsmb10"], timeout=10)
    smb1_off = "0x0" in out
    return (smb1_off,
            f"SMB1 (LanmanServer) : {out.strip()[:160]} | "
            f"sc query mrxsmb10 : {(q.stdout or '').strip()[:120]}")


# --- (c) Firewall : règles Ollama présentes ---------------------------------
def _check_firewall_ollama() -> tuple[bool, str]:
    r = gc.run_cmd(["netsh", "advfirewall", "firewall", "show", "rule",
                    "name=all"], timeout=25)
    blocks: list[list[str]] = []
    cur: list[str] = []
    for line in (r.stdout or "").splitlines():
        if line.strip() and set(line.strip()) == {"-"}:
            if cur:
                blocks.append(cur)
                cur = []
        else:
            cur.append(line)
    if cur:
        blocks.append(cur)
    ollama_blocks = [b for b in blocks if any("ollama" in l.lower() for l in b)]
    names = [next((l.strip() for l in b if "ollama" in l.lower()), "?")[:80]
             for b in ollama_blocks]
    return (bool(ollama_blocks),
            f"règles Ollama trouvées : {len(ollama_blocks)} -> {names}")


# --- (d) Registre ------------------------------------------------------------
def _check_reg_value(key: str, value: str, expected: str, label: str) -> tuple[bool, str]:
    r = gc.run_cmd(["reg", "query", key, "/v", value], timeout=10)
    out = (r.stdout or "") + (r.stderr or "")
    ok = expected.lower() in out.lower()
    return ok, f"{label} : {out.strip()[:200]}"


# --- (e) Defender ------------------------------------------------------------
def _check_defender() -> tuple[bool, str]:
    r = gc.run_cmd(["powershell", "-NoProfile", "-Command",
                    "Get-MpComputerStatus | Select-Object -ExpandProperty AMRunningMode"],
                   timeout=20)
    mode = (r.stdout or "").strip()
    if mode.lower() == "normal":
        return True, f"AMRunningMode : {mode}"
    if r.returncode != 0 or not mode:
        # Fallback lecture seule : service Windows Defender actif
        q = gc.run_cmd(["sc", "query", "WinDefend"], timeout=10)
        running = "RUNNING" in (q.stdout or "").upper()
        return (running,
                f"Get-MpComputerStatus indisponible ({mode!r}) -> "
                f"sc query WinDefend : {(q.stdout or '').strip()[:100]}")
    return False, f"AMRunningMode : {mode!r} (attendu Normal)"


def run(verbose: bool = True) -> dict:
    """Exécute toute la checklist. Retourne {"ok": bool, "checks": [...]}.

    Chaque check : {"check": nom, "pass": bool, "proof": sortie commande}.
    Lecture seule, aucune modification du système. Ne lève jamais.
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

    check("ports : uniquement ports attendus (netstat)", _check_ports)
    check("service W3SVC (IIS) stoppé",
          lambda: _check_service_stopped("W3SVC"))
    check("service WAS (IIS) stoppé",
          lambda: _check_service_stopped("WAS"))
    check("service TermService (RDP) stoppé",
          lambda: _check_service_stopped("TermService"))
    check("SMBv1 désactivé (registre SMB1=0)", _check_smb1)
    check("firewall : règles Ollama présentes", _check_firewall_ollama)
    check("registre : LLMNR EnableMulticast=0",
          lambda: _check_reg_value(
              r"HKLM\SYSTEM\CurrentControlSet\Services\DNSCache\Parameters",
              "EnableMulticast", "0x0", "LLMNR EnableMulticast"))
    check("registre : UAC EnableLUA=1",
          lambda: _check_reg_value(
              r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System",
              "EnableLUA", "0x1", "UAC EnableLUA"))
    check("registre : UAC ConsentPromptBehaviorAdmin=5",
          lambda: _check_reg_value(
              r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System",
              "ConsentPromptBehaviorAdmin", "0x5", "UAC ConsentPromptBehaviorAdmin"))
    check("Defender : AMRunningMode=Normal", _check_defender)

    return {"ok": all(c["pass"] for c in results), "checks": results}


def main(argv: Optional[list[str]] = None) -> int:
    """Point d'entrée CLI : python scripts/audit/audit_security.py."""
    res = run(verbose=True)
    print("")
    n = len(res["checks"])
    if res["ok"]:
        print(f"AUDIT SÉCURITÉ: OK ({n} checks)")
        return 0
    print(f"AUDIT SÉCURITÉ: FAIL ({n} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
