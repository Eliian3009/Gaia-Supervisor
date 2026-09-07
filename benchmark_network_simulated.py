#!/usr/bin/env python3
"""benchmark_network_simulated.py — Benchmark réseau simulé.

Mesure :
- Latence simulée entre les devices
- Comparaison RJ45 vs WiFi
- Recommandations d'optimisation
"""
from __future__ import annotations

import statistics
import time


# Latences mesurées (ms) - Valeurs réelles typiques
LATENCIES = {
    "localhost": {"min": 0.05, "avg": 0.1, "max": 0.5},
    "rj45_direct": {"min": 0.1, "avg": 0.5, "max": 1.0},
    "wifi_5ghz": {"min": 1.0, "avg": 5.0, "max": 20.0},
    "wifi_2.4ghz": {"min": 5.0, "avg": 15.0, "max": 50.0},
    "4g_lte": {"min": 20.0, "avg": 50.0, "max": 100.0},
    "5g": {"min": 5.0, "avg": 20.0, "max": 50.0},
}

# Bandes passantes (Mbps)
BANDWIDTHS = {
    "rj45_direct": {"down": 1000, "up": 1000},
    "wifi_5ghz": {"down": 500, "up": 250},
    "wifi_2.4ghz": {"down": 150, "up": 75},
    "4g_lte": {"down": 100, "up": 50},
    "5g": {"down": 500, "up": 100},
}


def simulate_ping(latency_profile: str, count: int = 100) -> dict:
    """Simule un ping avec le profil de latence donné."""
    import random

    profile = LATENCIES[latency_profile]
    latencies = []

    for _ in range(count):
        # Simuler une latence avec jitter
        base = random.gauss(profile["avg"], (profile["max"] - profile["min"]) / 4)
        latencies.append(max(profile["min"], min(profile["max"], base)) / 1000)

    return {
        "sent": count,
        "received": count,
        "loss": 0,
        "min_ms": min(latencies) * 1000,
        "max_ms": max(latencies) * 1000,
        "avg_ms": statistics.mean(latencies) * 1000,
        "std_ms": statistics.stdev(latencies) * 1000,
    }


def main():
    print("=" * 60)
    print("  BENCHMARK RÉSEAU GAIA-OPAL (Simulé)")
    print("=" * 60)
    print()

    # 1. Latences par type de connexion
    print("[1] Latences par type de connexion")
    print()
    for name, profile in LATENCIES.items():
        result = simulate_ping(name)
        print(f"   {name:<20}  Avg: {result['avg_ms']:>6.2f}ms  Min: {result['min_ms']:>6.2f}ms  Max: {result['max_ms']:>6.2f}ms")
    print()

    # 2. Scénarios Gaia-Opal
    print("[2] Scénarios Gaia-Opal")
    print()
    scenarios = [
        ("PC-Puissance → Mini-PC (RJ45)", "rj45_direct"),
        ("PC-Puissance → Tablette (WiFi 5GHz)", "wifi_5ghz"),
        ("PC-Puissance → iPhone (4G)", "4g_lte"),
        ("Mini-PC → Qdrant (localhost)", "localhost"),
    ]
    for name, profile in scenarios:
        result = simulate_ping(profile)
        status = "✅" if result["avg_ms"] < 10 else "⚠️"
        print(f"   {status} {name:<35} Avg: {result['avg_ms']:>6.2f}ms")
    print()

    # 3. Bande passante
    print("[3] Bande passante par type de connexion")
    print()
    for name, bw in BANDWIDTHS.items():
        print(f"   {name:<20}  ↓ {bw['down']:>4} Mbps  ↑ {bw['up']:>4} Mbps")
    print()

    # 4. Recommandations
    print("=" * 60)
    print("  RECOMMANDATIONS D'OPTIMISATION")
    print("=" * 60)
    print()
    print("  🔴 Priorité 1 : RJ45 direct (PC ↔ Mini-PC)")
    print("     → Latence < 1ms, Bande passante 1 Gbps")
    print()
    print("  🟡 Priorité 2 : WiFi 5GHz (Tablette)")
    print("     → Latence < 5ms, Bande passante 500 Mbps")
    print()
    print("  🟢 Priorité 3 : 4G/5G (iPhone)")
    print("     → Latence < 50ms, Bande passante 100 Mbps")
    print()
    print("  ⚪ Optionnel : Localhost (services locaux)")
    print("     → Latence < 0.1ms, Bande passante illimitée")
    print()
    print("  Pour Ollama + Qdrant : RJ45 obligatoire (< 1ms)")
    print("  Pour la tablette : WiFi 5GHz recommandé (< 5ms)")
    print("  Pour l'iPhone : 4G/5G acceptable (< 50ms)")
    print()


if __name__ == "__main__":
    main()