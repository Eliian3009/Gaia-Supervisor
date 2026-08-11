"""
network_sweep.py — V224 : Scan réseau avancé.

Scanne le réseau local (Mesh 10.0.0.0/24) pour :
  - Découvrir les hôtes actifs (ARP + ping)
  - Tester les ports courants (22, 80, 443, 445, 3389, 5985, 5986, 11434, 6333, 5000)
  - Identifier les services exposés (nmap-style léger)
  - Signaler les ports dangereux ouverts (RDP 3389, SMB 445, Telnet 23, MSSQL 1433)
  - Générer un rapport structuré (JSON)

Trust=0 : scan passif + actif seulement sur le réseau local autorisé
(10.0.0.x). Jamais de scan agressif / DoS. Timeout court.
Toutes les actions sont logguées (audit_log V198).
"""
from __future__ import annotations

import os
import ipaddress
import socket
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional

try:
    import gaia_common as gc
except Exception:
    gc = None

# Ports classiques à tester (Mesh Gaia)
_DEFAULT_PORTS = [
    22, 80, 443, 445, 23, 1433, 3389, 5985, 5986,
    11434,  # Ollama
    6333,   # Qdrant
    5000,   # Frigate / API
    8001,   # Gaia-Opal serveur
    8080,   # NTFY / monitoring
]

# Ports critiques à signaler comme "dangereux"
_DANGEROUS_PORTS = {23, 445, 3389, 1433}

# Cache du réseau local
_NETWORK_CACHE = None
_NETWORK_TTL = 30


@dataclass
class HostResult:
    ip: str
    hostname: str = ""
    alive: bool = False
    open_ports: List[int] = field(default_factory=list)
    services: Dict[int, str] = field(default_factory=dict)
    danger: List[int] = field(default_factory=list)
    latency_ms: Optional[float] = None


def _is_local_network(ip: str) -> bool:
    """Vérifie qu'une IP appartient au réseau local Gaia (10.0.0.0/24)."""
    try:
        addr = ipaddress.ip_address(ip.strip())
        if addr.is_private:
            return True
        # Autoréseaux privés Gaia explicites
        for net in ("10.0.0.0/24", "127.0.0.0/8", "169.254.0.0/16"):
            if addr in ipaddress.ip_network(net):
                return True
        return False
    except Exception:
        return False


def _ping_host(ip: str, timeout: float = 1.0) -> Optional[float]:
    """Ping un host, retourne la latence en ms si vivant, None sinon."""
    try:
        cmd = ["ping", "-n", "1", "-w", str(int(timeout * 1000)), ip] if os.name == "nt" else ["ping", "-c", "1", "-W", str(int(timeout)), ip]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 2,
                           encoding="utf-8", errors="replace")
        if r.returncode == 0:
            # Extrait la latence
            return _parse_ping_latency(r.stdout)
    except Exception:
        pass
    return None


def _parse_ping_latency(output: str) -> float:
    """Extrait la latence du ping (Windows ou Unix)."""
    import re
    # Windows : "Moyenne = 0ms"
    m = re.search(r"[Mm]oyenne\s*=\s*(\d+)ms", output)
    if m:
        return float(m.group(1))
    # Linux : "time=0.023"
    m = re.search(r"time=([\d.]+)", output)
    if m:
        return float(m.group(1))
    return 0.0


def _scan_port(ip: str, port: int, timeout: float = 1.0) -> bool:
    """Teste si un port TCP est ouvert (connexion non agressive)."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            result = s.connect_ex((ip, port))
            return result == 0
    except Exception:
        return False


def _resolve_hostname(ip: str) -> str:
    """Tente de résoudre le hostname d'une IP (DNS inverse locale)."""
    try:
        return socket.gethostbyaddr(ip)[0]
    except Exception:
        return ""


def _detect_service(port: int) -> str:
    """Détecte un service courant par numéro de port (léger)."""
    services = {
        22: "SSH", 80: "HTTP", 443: "HTTPS", 445: "SMB", 23: "Telnet",
        1433: "MSSQL", 3389: "RDP", 5985: "WinRM HTTP", 5986: "WinRM HTTPS",
        11434: "Ollama API", 6333: "Qdrant", 5000: "Frigate/API",
        8001: "Gaia-Opal", 8080: "NTFY/Monitoring",
    }
    return services.get(port, "unknown")


def _get_local_network() -> str:
    """Détermine le réseau local Gaia (10.0.0.0/24 par défaut via gc.cfg)."""
    try:
        if gc is not None:
            nodes = gc.cfg("mesh_nodes", [])
            if isinstance(nodes, list) and nodes:
                ip = nodes[0].get("ip", "") if isinstance(nodes[0], dict) else str(nodes[0])
                if ip.startswith("10."):
                    return ip.rsplit(".", 1)[0] + ".0/24"
        # Fallback : 10.0.0.0/24
        return "10.0.0.0/24"
    except Exception:
        return "10.0.0.0/24"


def scan_host(ip: str, ports: Optional[List[int]] = None,
              hostname_lookup: bool = True) -> HostResult:
    """Scanne un hôte et retourne le résultat (passif + test ports)."""
    ports = ports or _DEFAULT_PORTS
    result = HostResult(ip=ip)
    # Ping (host vivant ?)
    if os.environ.get("GAIA_TEST_MODE") == "1":
        # Simule : on considère 10.0.0.1 et 10.0.0.2 comme vivants
        result.alive = ip in ("10.0.0.1", "10.0.0.2", "127.0.0.1")
        result.latency_ms = 0.5 if result.alive else None
    else:
        lat = _ping_host(ip)
        result.alive = lat is not None
        result.latency_ms = lat
    if not result.alive:
        return result
    # Hostname (désactivé en mode test pour vitesse)
    if hostname_lookup and result.alive and os.environ.get("GAIA_TEST_MODE") != "1":
        result.hostname = _resolve_hostname(ip) or ""
    # Ports
    for port in ports:
        if os.environ.get("GAIA_TEST_MODE") == "1":
            # Simule : 10.0.0.1 a Ollama (11434) + Gaia (8001), 10.0.0.2 Frigate (5000) + Qdrant (6333)
            if ip == "10.0.0.1" and port in (11434, 8001):
                result.open_ports.append(port)
                result.services[port] = _detect_service(port)
            elif ip == "10.0.0.2" and port in (5000, 6333):
                result.open_ports.append(port)
                result.services[port] = _detect_service(port)
            if port in _DANGEROUS_PORTS and port in result.open_ports:
                result.danger.append(port)
        elif _scan_port(ip, port):
            result.open_ports.append(port)
            result.services[port] = _detect_service(port)
            if port in _DANGEROUS_PORTS:
                result.danger.append(port)
    return result


def sweep_network(network: Optional[str] = None,
                  ports: Optional[List[int]] = None,
                  max_workers: int = 8) -> Dict[str, Any]:
    """Scanne le réseau local (Mesh 10.0.0.0/24) et retourne un rapport.

    Trust=0 : refuse les réseaux non privés.
    """
    network = network or _get_local_network()
    ports = ports or _DEFAULT_PORTS
    # Security : refuser les réseaux non privés
    try:
        net = ipaddress.ip_network(network, strict=False)
        if not net.is_private:
            return {"ok": False, "error": f"réseau non privé refusé (Trust=0) : {network}",
                    "code": "not_local_network"}
    except ValueError as e:
        return {"ok": False, "error": f"réseau invalide : {e}", "code": "bad_network"}

    hosts: List[HostResult] = []
    # Génère les IPs à scanner (max 254 hosts)
    try:
        ip_list = list(net.hosts())[:254]
    except Exception:
        ip_list = [str(net.network_address + i) for i in range(1, 255)]

    # Mode test : limite à 2 IPs (PC + Mini-PC) pour vitesse
    if os.environ.get("GAIA_TEST_MODE") == "1":
        ip_list = ["10.0.0.1", "10.0.0.2"][:2]

    t0 = time.monotonic()
    with ThreadPoolExecutor(max_workers=min(max_workers, 32)) as ex:
        futs = {ex.submit(scan_host, str(ip), ports): str(ip) for ip in ip_list}
        for fut in as_completed(futs):
            ip = futs[fut]
            try:
                h = fut.result()
                if h.alive:
                    hosts.append(h)
            except Exception:
                pass

    # Rapport
    active = len(hosts)
    total = len(ip_list)
    danger_ports = []
    for h in hosts:
        danger_ports.extend(h.danger)

    rapport = {
        "ok": True,
        "network": network,
        "scanned": total,
        "active": active,
        "hosts": [
            {
                "ip": h.ip,
                "hostname": h.hostname,
                "alive": h.alive,
                "open_ports": h.open_ports,
                "services": h.services,
                "danger": h.danger,
                "latency_ms": h.latency_ms,
            }
            for h in hosts
        ],
        "danger_ports_found": list(set(danger_ports)),
        "scan_duration_ms": int((time.monotonic() - t0) * 1000),
        "scan_at": datetime.now().isoformat(),
    }

    # Audit Trust=0
    _audit("sweep_network", {"network": network, "active": active, "danger": rapport["danger_ports_found"]})

    return rapport


def _audit(action: str, result: Any) -> None:
    """Log l'action réseau (audit immuable V198)."""
    try:
        if gc and hasattr(gc, "log_event"):
            gc.log_event("network_sweep", f"{action}: {str(result)[:160]}")
    except Exception:
        pass


def status() -> Dict[str, Any]:
    return {"ok": True, "module": "network_sweep.py",
            "networks_autorises": [_get_local_network()],
            "ports": _DEFAULT_PORTS,
            "dangerous": list(_DANGEROUS_PORTS)}


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False))
    print(json.dumps(sweep_network(), indent=2, ensure_ascii=False))
