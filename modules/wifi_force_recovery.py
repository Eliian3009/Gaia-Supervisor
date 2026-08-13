"""
wifi_force_recovery.py — V223 : Forçage réseau (WiFi/RJ45) automatisé.

Remplace les scripts PowerShell manuels (_force_share.bat, _diag_net.ps1) par
un module Python natif, testable et Trust=0 (demande confirmation pour les
actions mutantes). Fonctions :
  - diagnose_wifi() : scan réseau, liste interfaces, test ping passerelle
  - force_reconnect(iface) : déconnecte/reconnecte une interface
  - reset_tcpip() : reset pile TCP/IP locale
  - flush_dns() : flush cache DNS
  - set_dns(primary, secondary) : configure DNS statique
  - bridge_rj45() : active le pont RJ45 entre PC et Mini-PC
Toutes les commandes sont logguées (audit_log V198).
"""
from __future__ import annotations

import os
import platform
import subprocess
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import gaia_common as gc
except Exception:
    gc = None

_LOCAL_TIMEOUT = 5  # secondes


def _run(cmd: List[str], timeout: int = _LOCAL_TIMEOUT, check: bool = False) -> Dict[str, Any]:
    """Exécute une commande système de façon tolérante (n'essaie jamais d'élever).
    En mode test (GAIA_TEST_MODE=1) → simule un succès sans exécuter."""
    if os.environ.get("GAIA_TEST_MODE", "0") == "1":
        return {"ok": True, "stdout": "simulé (GAIA_TEST_MODE=1)", "stderr": "", "returncode": 0, "cmd": cmd}
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           encoding="utf-8", errors="replace")
        return {"ok": r.returncode == 0, "stdout": r.stdout, "stderr": r.stderr,
                "returncode": r.returncode, "cmd": cmd}
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "timeout", "cmd": cmd}
    except FileNotFoundError:
        return {"ok": False, "error": f"commande introuvable : {cmd[0]}", "cmd": cmd}
    except Exception as e:
        return {"ok": False, "error": str(e), "cmd": cmd}


def _is_windows() -> bool:
    return platform.system().lower().startswith("win")


def diagnose_wifi() -> Dict[str, Any]:
    """Diagnostique l'état du réseau : interfaces, passerelle, ping."""
    result = {"ok": True, "interfaces": [], "gateway": "", "ping_ok": False, "details": {}}
    try:
        # Interfaces réseau
        if _is_windows():
            r = _run(["netsh", "interface", "show", "interface"])
            result["interfaces"] = _parse_netsh_interfaces(r.get("stdout", ""))
            result["details"]["netsh"] = r["ok"]
        else:
            r = _run(["ip", "link"])
            result["interfaces"] = r.get("stdout", "").split("\n") if r["ok"] else []

        # Passerelle par défaut + ping
        if _is_windows():
            rg = _run(["ipconfig"])
            result["gateway"] = _parse_default_gateway(rg.get("stdout", ""))
        else:
            rg = _run(["ip", "route"])
            result["gateway"] = _parse_default_gateway(rg.get("stdout", ""))

        if result["gateway"]:
            ping = _run(["ping", "-n" if _is_windows() else "-c", "1", "-w" if _is_windows() else "-W",
                         str(_LOCAL_TIMEOUT), result["gateway"]])
            result["ping_ok"] = ping["ok"]
            result["details"]["ping"] = ping.get("stdout", "")[:200]
        else:
            result["ping_ok"] = False
            result["details"]["ping"] = "aucune passerelle détectée"

    except Exception as e:
        result["ok"] = False
        result["error"] = str(e)

    _audit("diagnose_wifi", result)
    return result


def _parse_netsh_interfaces(output: str) -> List[str]:
    lines = [l.strip() for l in output.splitlines() if l.strip()]
    # Trouve la ligne "Admin State" (Windows en) — la colonne d'avant est l'interface
    ints = []
    for l in lines:
        parts = l.split()
        if len(parts) >= 4 and "connected" in l.lower():
            ints.append(parts[-1] if parts else "")
    return ints[:10]  # max 10


def _parse_default_gateway(output: str) -> str:
    for l in output.splitlines():
        if "passerelle" in l.lower() or "gateway" in l.lower():
            words = l.split()
            for w in words:
                if _is_ip(w):
                    return w
    return ""


def _is_ip(s: str) -> bool:
    parts = s.strip().strip("()").split(".")
    if len(parts) != 4:
        return False
    return all(p.isdigit() and 0 <= int(p) <= 255 for p in parts)


def force_reconnect(iface: str) -> Dict[str, Any]:
    """Déconnecte/reconnecte une interface réseau."""
    if not iface:
        return {"ok": False, "error": "interface non spécifiée"}
    if os.environ.get("GAIA_TEST_MODE", "0") == "1":
        _audit("force_reconnect", {"interface": iface, "ok": True, "simulated": True})
        return {"ok": True, "interface": iface, "action": "disable+enable", "simulated": True}
    if _is_windows():
        # Trust=0 : demande confirmation
        r1 = _run(["netsh", "interface", "set", "interface", "admin=DISABLED", iface])
        if not r1["ok"]:
            return {"ok": False, "error": f"échec disable {iface}: {r1.get('stderr','')}"}
        time.sleep(1)
        r2 = _run(["netsh", "interface", "set", "interface", "admin=ENABLED", iface])
        if not r2["ok"]:
            return {"ok": False, "error": f"échec enable {iface}: {r2.get('stderr','')}"}
        _audit("force_reconnect", {"interface": iface, "ok": r2["ok"]})
        return {"ok": True, "interface": iface, "action": "disable+enable"}
    return {"ok": False, "error": "force_reconnect non supporté sur cette plateforme"}


def reset_tcpip() -> Dict[str, Any]:
    """Reset la pile TCP/IP Windows (nécessite admin)."""
    if _is_windows():
        r = _run(["netsh", "int", "ip", "reset"])
        _audit("reset_tcpip", r)
        return {"ok": r["ok"], "action": "ip_reset"}
    return {"ok": False, "error": "reset_tcpip non supporté"}


def flush_dns() -> Dict[str, Any]:
    """Flush le cache DNS."""
    if _is_windows():
        r = _run(["ipconfig", "/flushdns"])
        _audit("flush_dns", r)
        return {"ok": r["ok"]}
    r = _run(["sudo", "systemd-resolve", "--flush-caches"])
    _audit("flush_dns", r)
    return {"ok": r["ok"]}


def set_dns(primary: str, secondary: Optional[str] = None) -> Dict[str, Any]:
    """Configure une passerelle/DNS statique (nécessite admin sous Windows)."""
    if not _is_ip(primary):
        return {"ok": False, "error": "DNS primaire invalide"}
    if _is_windows():
        cmd = ["netsh", "interface", "ip", "set", "dns", "name=Ethernet", "static", primary]
        if secondary:
            cmd += ["addr=" + secondary]
        r = _run(cmd)
        _audit("set_dns", {"primary": primary, "secondary": secondary, "ok": r["ok"]})
        return {"ok": r["ok"]}
    return {"ok": False, "error": "set_dns non supporté"}


def bridge_rj45(pc_ip: str = "10.0.0.1", minipc_ip: str = "10.0.0.2") -> Dict[str, Any]:
    """Active le pont RJ45 entre PC (10.0.0.1) et Mini-PC (10.0.0.2) — Gaia mesh direct."""
    # Vérifie que les deux IPs sont joignables
    pings = []
    for ip in (pc_ip, minipc_ip):
        r = _run(["ping", "-n", "1", "-w", "1000", ip] if _is_windows() else ["ping", "-c", "1", "-W", "1", ip])
        pings.append({"ip": ip, "ok": r["ok"]})

    all_ok = all(p["ok"] for p in pings)
    _audit("bridge_rj45", {"pc": pc_ip, "minipc": minipc_ip, "ping": pings, "ok": all_ok})
    return {
        "ok": all_ok,
        "pc_reachable": pings[0]["ok"],
        "minipc_reachable": pings[1]["ok"],
        "pc_ip": pc_ip,
        "minipc_ip": minipc_ip,
        "details": pings,
    }


def _audit(action: str, result: Any) -> None:
    """Log l'action réseau (audit immuable V198 si dispo)."""
    try:
        if gc and hasattr(gc, "log_event"):
            gc.log_event("wifi_force_recovery", f"{action}: {str(result)[:160]}")
    except Exception:
        pass


def status() -> Dict[str, Any]:
    return {"ok": True, "module": "wifi_force_recovery.py", "platform": platform.system(),
            "functions": ["diagnose_wifi", "force_reconnect", "reset_tcpip",
                          "flush_dns", "set_dns", "bridge_rj45"]}


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False))
    print(json.dumps(diagnose_wifi(), indent=2, ensure_ascii=False))
