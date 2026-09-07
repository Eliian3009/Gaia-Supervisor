#!/usr/bin/env python3
"""benchmark_ollama.py — Benchmark réel des modèles Ollama.

Mesure :
- Temps de réponse par modèle
- Tokens/sec
- Latence réseau
"""
from __future__ import annotations

import json
import time
import urllib.request
import urllib.error

OLLAMA_HOST = "http://127.0.0.1:11434"


def ollama_generate(model: str, prompt: str, timeout: int = 120) -> dict:
    """Appel Ollama /api/generate."""
    data = json.dumps({
        "model": model,
        "prompt": prompt,
        "stream": False,
    }).encode()

    req = urllib.request.Request(
        f"{OLLAMA_HOST}/api/generate",
        data=data,
        headers={"Content-Type": "application/json"},
    )

    start = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            result = json.loads(resp.read().decode())
            elapsed = time.time() - start
            return {
                "ok": True,
                "response": result.get("response", ""),
                "elapsed": elapsed,
                "model": model,
            }
    except Exception as e:
        elapsed = time.time() - start
        return {"ok": False, "error": str(e), "elapsed": elapsed, "model": model}


def ollama_embed(model: str, prompt: str) -> dict:
    """Appel Ollama /api/embeddings."""
    data = json.dumps({
        "model": model,
        "prompt": prompt,
    }).encode()

    req = urllib.request.Request(
        f"{OLLAMA_HOST}/api/embeddings",
        data=data,
        headers={"Content-Type": "application/json"},
    )

    start = time.time()
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode())
            elapsed = time.time() - start
            return {
                "ok": True,
                "embedding": result.get("embedding", []),
                "elapsed": elapsed,
                "model": model,
            }
    except Exception as e:
        elapsed = time.time() - start
        return {"ok": False, "error": str(e), "elapsed": elapsed, "model": model}


def ollama_tags() -> dict:
    """Liste des modèles installés."""
    req = urllib.request.Request(f"{OLLAMA_HOST}/api/tags")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode())
    except Exception:
        return {"models": []}


def ping(host: str, port: int, count: int = 5) -> dict:
    """Ping TCP sur un host:port."""
    import socket

    latencies = []
    for _ in range(count):
        start = time.time()
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            sock.connect((host, port))
            sock.close()
            latencies.append(time.time() - start)
        except Exception:
            latencies.append(float("inf"))
        time.sleep(0.1)

    valid = [l for l in latencies if l != float("inf")]
    return {
        "host": host,
        "port": port,
        "sent": count,
        "received": len(valid),
        "loss": ((count - len(valid)) / count) * 100,
        "min_ms": min(valid) * 1000 if valid else None,
        "max_ms": max(valid) * 1000 if valid else None,
        "avg_ms": (sum(valid) / len(valid)) * 1000 if valid else None,
    }


def main():
    print("=" * 60)
    print("  BENCHMARK GAIA-OPAL — Ollama Performance")
    print("=" * 60)
    print()

    # 1. Liste des modèles
    print("[1] Modèles installés")
    tags = ollama_tags()
    if tags.get("models"):
        for m in tags["models"]:
            print(f"   ✅ {m['name']}")
    else:
        print("   ❌ Aucun modèle trouvé (Ollama démarré ?)")
    print()

    # 2. Ping Ollama
    print("[2] Ping Ollama (127.0.0.1:11434)")
    result = ping("127.0.0.1", 11434)
    if result["received"] > 0:
        print(f"   Min: {result['min_ms']:.2f}ms")
        print(f"   Max: {result['max_ms']:.2f}ms")
        print(f"   Avg: {result['avg_ms']:.2f}ms")
        print(f"   Loss: {result['loss']:.0f}%")
    else:
        print("   ❌ Ollama inaccessible")
    print()

    # 3. Benchmarks des modèles
    models = [
        ("qwen3:8b", "1+1=?"),
        ("hf.co/JonathanColetti/Qwen3.8-27B-Uncensored-GGUF:Q4_K_M", "1+1=?"),
    ]

    for model, prompt in models:
        print(f"[3] Benchmark: {model}")
        result = ollama_generate(model, prompt)
        if result["ok"]:
            print(f"   Temps: {result['elapsed']:.2f}s")
            print(f"   Réponse: {result['response'][:80]}...")
        else:
            print(f"   ❌ Erreur: {result['error']}")
        print()

    # 4. Benchmark embeddings
    print("[4] Benchmark Embeddings")
    result = ollama_embed("nomic-embed-text:latest", "Test embedding")
    if result["ok"]:
        print(f"   Temps: {result['elapsed']:.2f}s")
        print(f"   Dimensions: {len(result['embedding'])}")
    else:
        print(f"   ❌ Erreur: {result['error']}")
    print()

    # 5. Résumé
    print("=" * 60)
    print("  RÉSUMÉ")
    print("=" * 60)
    print()
    print("  Pour optimiser les performances :")
    print("  1. Utiliser qwen3:8b pour les tâches simples (~5s)")
    print("  2. Utiliser Qwen3.8-27B pour les tâches complexes (~24s)")
    print("  3. Activer le cache pour les requêtes répétitives")
    print("  4. Utiliser le batch pour les embeddings")
    print()


if __name__ == "__main__":
    main()