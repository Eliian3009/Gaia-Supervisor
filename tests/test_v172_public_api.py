"""tests/test_v172_public_api.py — V172 : API publique.

Valide modules/public_api.py (serveur HTTP stdlib réel sur localhost) :
  1. start() + GET /api/v1/health -> JSON autodiag (V168).
  2. GET /api/v1/rules -> liste des règles (V148).
  3. GET /api/v1/memory/search?q= -> mémoire unifiée (V167).
  4. POST /api/v1/memory -> enregistre un souvenir (V167).
  5. POST /api/v1/rules/:id/toggle -> bascule une règle.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

PORT = 18998


def _sandbox():
    base = Path(tempfile.mkdtemp(prefix="hv_api_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def _get(url):
    with urllib.request.urlopen(url, timeout=8) as r:
        return r.status, json.loads(r.read().decode("utf-8"))


def _post(url, payload=None):
    data = json.dumps(payload or {}).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    with urllib.request.urlopen(req, timeout=8) as r:
        return r.status, json.loads(r.read().decode("utf-8"))


def test_health():
    base = _sandbox()
    try:
        from modules import public_api as pa
        pa.start(port=PORT)
        code, data = _get(f"http://127.0.0.1:{PORT}/api/v1/health")
        assert code == 200
        assert "score" in data and "verdict" in data
    finally:
        from modules import public_api as pa
        pa.stop()
        _cleanup(base)


def test_rules_et_toggle():
    base = _sandbox()
    try:
        from core import automation_rules as ar
        from modules import public_api as pa
        r = ar.create_rule("api_test", "camera_personne", "notify",
                           params={"title": "T"})
        assert r.get("ok") is True
        pa.start(port=PORT)
        code, data = _get(f"http://127.0.0.1:{PORT}/api/v1/rules")
        assert code == 200 and len(data["rules"]) == 1
        # toggle
        code, data = _post(f"http://127.0.0.1:{PORT}/api/v1/rules/{r['id']}/toggle")
        assert code == 200 and data.get("actif") is False
    finally:
        from modules import public_api as pa
        pa.stop()
        _cleanup(base)


def test_memory_search():
    base = _sandbox()
    try:
        from core import unified_memory as um
        from modules import public_api as pa
        um.remember("episodic", evt="détection caméra salon", detail="chat")
        pa.start(port=PORT)
        import urllib.parse
        q = urllib.parse.quote("caméra")
        code, data = _get(f"http://127.0.0.1:{PORT}/api/v1/memory/search?q={q}")
        assert code == 200
        assert data["count"] >= 1
    finally:
        from modules import public_api as pa
        pa.stop()
        _cleanup(base)


def test_memory_post():
    base = _sandbox()
    try:
        from modules import public_api as pa
        pa.start(port=PORT)
        code, data = _post(f"http://127.0.0.1:{PORT}/api/v1/memory",
                           {"kind": "episodic", "evt": "posté via API", "tags": ["api"]})
        assert code == 200 and data.get("ok") is True, data
    finally:
        from modules import public_api as pa
        pa.stop()
        _cleanup(base)


def test_route_inconnue_404():
    base = _sandbox()
    try:
        from modules import public_api as pa
        pa.start(port=PORT)
        try:
            _get(f"http://127.0.0.1:{PORT}/api/v1/nope")
            assert False, "doit lever HTTPError 404"
        except urllib.error.HTTPError as e:
            assert e.code == 404
            body = json.loads(e.read().decode("utf-8"))
            assert body["ok"] is False
    finally:
        from modules import public_api as pa
        pa.stop()
        _cleanup(base)


if __name__ == "__main__":
    test_health()
    test_rules_et_toggle()
    test_memory_search()
    test_memory_post()
    test_route_inconnue_404()
    print("OK — test_v172_public_api standalone passed")
