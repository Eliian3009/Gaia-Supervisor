#!/usr/bin/env python3
"""benchmark_network.py — Benchmark réseau Gaia-Opal.

Mesure :
- Latence entre les devices
- Débit réseau
- Qualité de connexion
"""
from __future__ import annotations

import json
import socket
import statistics
import time
import urllib.request


# Configuration des devices
DEVICES = {
    "pc-puissance": {"ip": "10.0.0.1", "port": 8080},
    "mini-pc": {"ip": "10.0.0.2", "port": 8000},
    "tablette": {"ip": "10.0.0.10", "port": 8080},
    "iphone": {"ip": "10.0.0.11", "port": 443},
}


def ping_tcp(host: str, port: int, count: int = 10) -> dict:
    """Ping TCP sur un host:port."""
    latencies = []
    errors = 0

    for _ in range(count):
        start = time.time()
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            sock.connect((host, port))
            sock.close()
            latencies.append(time.time() - start)
        except Exception:
            errors += 1
            latencies.append(float("inf"))
        time.sleep(0.05)

    valid = [l for l in latencies if l != float("inf")]
    return {
        "host": host,
        "port": port,
        "sent": count,
        "received": len(valid),
        "loss": (errors / count) * 100,
        "min_ms": min(valid) * 1000 if valid else None,
        "max_ms": max(valid) * 1000 if valid else None,
        "avg_ms": (sum(valid) / len(valid)) * 1000 if valid else None,
        "std_ms": statistics.stdev(valid) * 1000 if len(valid) > 1 else 0,
    }


def check_service(name: str, url: str) -> dict:
    """Vérifie si un service répond."""
    start = time.time()
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=5) as resp:
            elapsed = time.time() - start
            return {
                "name": name,
                "url": url,
                "ok": True,
                "status": resp.status,
                "elapsed_ms": elapsed * 1000,
            }
    except Exception as e:
        elapsed = time.time() - start
        return {
            "name": name,
            "url": url,
            "ok": False,
            "error": str(e),
            "elapsed_ms": elapsed * 1000,
        }


def main():
    print("=" * 60)
    print("  BENCHMARK RÉSEAU GAIA-OPAL")
    print("=" * 60)
    print()

    # 1. Ping des devices
    print("[1] Ping des devices")
    print()
    for name, info in DEVICES.items():
        print(f"   {name} ({info['ip']}:{info['port']})")
        result = ping_tcp(info["ip"], info["port"])
        if result["received"] > 0:
            print(f"      Min: {result['min_ms']:.2f}ms")
            print(f"      Max: {result['max_ms']:.2f}ms")
            print(f"      Avg: {result['avg_ms']:.2f}ms")
            print(f"      Std: {result['std_ms']:.2f}ms")
            print(f"      Loss: {result['loss']:.0f}%")
        else:
            print(f"      ❌ Inaccessible")
        print()

    # 2. Vérification des services
    print("[2] Vérification des services")
    print()
    services = [
        ("Ollama (PC)", "http://10.0.0.1:11434/api/tags"),
        ("Ollama (Mini-PC)", "http://10.0.0.2:11434/api/tags"),
        ("Qdrant (Mini-PC)", "http://10.0.0.2:6333/collections"),
        ("RAG Server (Mini-PC)", "http://10.0.0.2:8000/health"),
        ("Gaia-Opal (PC)", "http://10.0.0.1:8080"),
        ("Gaia-Opal (Tablette)", "http://10.0.0.10:8080"),
    ]

    for name, url in services:
        result = check_service(name, url)
        if result["ok"]:
            print(f"   ✅ {name}: {result['elapsed_ms']:.0f}ms")
        else:
            print(f"   ❌ {name}: {result['error']}")
    print()

    # 3. Recommandations
    print("=" * 60)
    print("  RECOMMANDATIONS")
    print("=" * 60)
    print()
    print("  Pour optimiser le réseau :")
    print("  1. RJ45 direct entre PC-Puissance et Mini-PC (< 1ms)")
    print("  2. WiFi 5GHz pour la tablette (< 5ms)")
    print("  3. WiFi ou 4G/5G pour l'iPhone (< 50ms)")
    print("  4. Désactiver le WiFi si RJ45 disponible")
    print("  5. Utiliser des IP fixes pour éviter le DHCP")
    print()


if __name__ == "__main__":
    main()