"""tests/test_v149_mobile_gateway.py — V149 : accès mobile.

Valide modules/mobile_gateway.py (serveur HTTP stdlib réel sur localhost) :
  1. start() démarre le serveur et GET / renvoie le HTML mobile.
  2. GET /api/status renvoie le JSON d'observabilité (local + peer).
  3. GET /api/snapshot renvoie 404 propre si caméra indisponible (jamais 500).
  4. POST /api/rule/<id>/toggle bascule une règle V148 (réelle).
  5. stop() arrête proprement.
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

PORT = 18999


def _sandbox():
    base = Path(tempfile.mkdtemp(prefix="hv_mobile_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def _get(url):
    with urllib.request.urlopen(url, timeout=5) as r:
        return r.status, r.read().decode("utf-8", errors="replace")


def _post(url):
    req = urllib.request.Request(url, method="POST")
    with urllib.request.urlopen(req, timeout=5) as r:
        return r.status, r.read().decode("utf-8", errors="replace")


def test_html_mobile_et_status():
    base = _sandbox()
    try:
        from modules import mobile_gateway as mg
        r = mg.start(port=PORT)
        assert r.get("ok") is True, r
        # GET / -> HTML
        code, body = _get(f"http://127.0.0.1:{PORT}/")
        assert code == 200
        assert "<html" in body and "Gaia" in body
        # GET /api/status -> JSON observabilité
        code, body = _get(f"http://127.0.0.1:{PORT}/api/status")
        assert code == 200
        data = json.loads(body)
        assert "local" in data and "global" in data
    finally:
        from modules import mobile_gateway as mg
        mg.stop()
        _cleanup(base)


def test_snapshot_camera_404_propre():
    base = _sandbox()
    try:
        from modules import mobile_gateway as mg
        mg.start(port=PORT)
        # caméra pas forcément dispo -> 404 JSON propre, JAMAIS 500
        try:
            code, body = _get(f"http://127.0.0.1:{PORT}/api/snapshot")
        except urllib.error.HTTPError as e:
            code, body = e.code, e.read().decode("utf-8", errors="replace")
        assert code in (200, 404), (code, body)
        data = json.loads(body)
        assert "ok" in data
    finally:
        from modules import mobile_gateway as mg
        mg.stop()
        _cleanup(base)


def test_toggle_regle_v148():
    base = _sandbox()
    try:
        from core import automation_rules as ar
        from modules import mobile_gateway as mg
        r = ar.create_rule("mobile_test", "camera_personne", "notify",
                           params={"title": "T"})
        assert r.get("ok") is True
        rid = r["id"]
        mg.start(port=PORT)
        # toggle -> actif False
        code, body = _post(f"http://127.0.0.1:{PORT}/api/rule/{rid}/toggle")
        assert code == 200, body
        data = json.loads(body)
        assert data.get("ok") is True and data.get("actif") is False
        # toggle à nouveau -> actif True
        code, body = _post(f"http://127.0.0.1:{PORT}/api/rule/{rid}/toggle")
        data = json.loads(body)
        assert data.get("actif") is True
    finally:
        from modules import mobile_gateway as mg
        mg.stop()
        _cleanup(base)


if __name__ == "__main__":
    test_html_mobile_et_status()
    test_snapshot_camera_404_propre()
    test_toggle_regle_v148()
    print("OK — test_v149_mobile_gateway standalone passed")
