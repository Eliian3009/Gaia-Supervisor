"""tests/test_v186_web_monitor.py — V186 : monitoring web.

Valide modules/web_monitor.py (serveur HTTP stdlib réel sur localhost) :
  1. dashboard_html() contient le score + les lignes de services.
  2. start() + GET /dashboard sert le HTML (200).
  3. GET /api/v1/health sert le JSON auto-diag (V168).
  4. La page est en lecture seule (aucune route mutante).
  5. stop() libère le serveur.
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

PORT = 18987


def _sandbox():
    base = Path(tempfile.mkdtemp(prefix="hv_mon_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def _get(url):
    with urllib.request.urlopen(url, timeout=8) as r:
        return r.status, r.read().decode("utf-8")


def test_dashboard_html():
    from modules import web_monitor as wm
    html = wm.dashboard_html()
    assert "Monitoring" in html
    assert "score" in html.lower()
    assert "auto-diag" in html or "V168" in html


def test_dashboard_route():
    base = _sandbox()
    try:
        from modules import web_monitor as wm
        wm.start(port=PORT)
        code, body = _get(f"http://127.0.0.1:{PORT}/dashboard")
        assert code == 200
        assert "Gaia-Opal" in body
    finally:
        from modules import web_monitor as wm
        wm.stop()
        _cleanup(base)


def test_health_json():
    base = _sandbox()
    try:
        from modules import web_monitor as wm
        wm.start(port=PORT)
        code, body = _get(f"http://127.0.0.1:{PORT}/api/v1/health")
        assert code == 200
        data = json.loads(body)
        assert "score" in data and "checks" in data
    finally:
        from modules import web_monitor as wm
        wm.stop()
        _cleanup(base)


def test_lecture_seule():
    base = _sandbox()
    try:
        from modules import web_monitor as wm
        wm.start(port=PORT)
        # aucune route POST/mutante exposée -> 404 sur inconnue
        try:
            _get(f"http://127.0.0.1:{PORT}/api/v1/delete_everything")
            assert False, "doit lever 404"
        except urllib.error.HTTPError as e:
            assert e.code == 404
    finally:
        from modules import web_monitor as wm
        wm.stop()
        _cleanup(base)


def test_stop_libere():
    base = _sandbox()
    try:
        from modules import web_monitor as wm
        wm.start(port=PORT)
        assert wm.status()["running"] is True
        wm.stop()
        assert wm.status()["running"] is False
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_dashboard_html()
    test_dashboard_route()
    test_health_json()
    test_lecture_seule()
    test_stop_libere()
    print("OK — test_v186_web_monitor standalone passed")