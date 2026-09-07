#!/usr/bin/env python3
"""Bridge Python ↔ Rust pour Gaia-Opal (stdlib only)."""

import urllib.request
import urllib.error
import json
import time

RUST_URL = "http://localhost:8080"


def get(path):
    try:
        with urllib.request.urlopen(f"{RUST_URL}{path}", timeout=5) as resp:
            return json.loads(resp.read()), resp.status
    except urllib.error.URLError as e:
        return {"error": str(e)}, 0


def post(path, payload):
    try:
        data = json.dumps(payload).encode()
        req = urllib.request.Request(f"{RUST_URL}{path}", data=data, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            return json.loads(resp.read()), resp.status
    except urllib.error.URLError as e:
        return {"error": str(e)}, 0


def test_health():
    data, status = get("/health")
    assert status == 200, f"status={status}"
    assert data.get("status") == "ok"
    print(f"✅ /health → {data}")
    return data


def test_mesh_devices():
    data, status = get("/mesh/devices")
    assert status == 200
    devices = data.get("devices", [])
    assert len(devices) == 4
    names = [d["name"] for d in devices]
    assert "pc-puissance" in names
    assert "mini-pc" in names
    print(f"✅ /mesh/devices → {len(devices)} devices: {names}")
    return data


def test_mesh_ping():
    data, status = post("/mesh/ping", {"host": "127.0.0.1", "port": 8080, "count": 3})
    assert status == 200
    assert data.get("sent") == 3
    assert data.get("received") == 3
    assert data.get("avg_ms", 0) > 0
    print(f"✅ /mesh/ping → avg={data['avg_ms']:.3f}ms")
    return data


def test_vector_search():
    data, status = post("/vector/search", {"query": "TRUST=0", "top_k": 2})
    assert status == 200
    results = data.get("results", [])
    assert len(results) > 0
    print(f"✅ /vector/search → {len(results)} résultats")
    return data


def test_vector_index():
    data, status = post("/vector/index", {"text": "test bridge python"})
    assert status == 200
    assert data.get("ok") is True
    print("✅ /vector/index → OK")
    return data


def test_security_token():
    data, status = post("/security/token", {"subject": "bridge", "role": "admin"})
    assert status == 200
    assert data.get("ok") is True
    assert "token" in data
    print("✅ /security/token → OK")
    return data


def test_persistence():
    data, status = post("/persistence/set", {"key": "bridge_key", "value": "bridge_val"})
    assert status == 200
    assert data.get("ok") is True
    print("✅ /persistence/set → OK")

    data, status = get("/persistence/get?key=bridge_key")
    assert status == 200
    assert data.get("ok") is True
    assert "bridge_val" in data.get("value", "")
    print("✅ /persistence/get → OK")
    return data


def test_performance():
    start = time.time()
    for _ in range(100):
        get("/health")
    elapsed = time.time() - start
    avg_ms = (elapsed / 100) * 1000
    print(f"✅ perf → 100 req en {elapsed:.3f}s (avg={avg_ms:.2f}ms)")
    return {"avg_ms": avg_ms}


if __name__ == "__main__":
    print("=" * 50)
    print("🔌 Bridge Python ↔ Rust — Tests d'intégration")
    print("=" * 50)

    try:
        test_health()
        test_mesh_devices()
        test_mesh_ping()
        test_vector_search()
        test_vector_index()
        test_security_token()
        test_persistence()
        test_performance()

        print("=" * 50)
        print("✅ TOUS LES TESTS PASSENT")
        print("=" * 50)
    except Exception as e:
        print(f"❌ ERREUR: {e}")
        raise