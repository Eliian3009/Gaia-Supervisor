"""
tests/test_v228_oauth_qr.py — V228 : OAuth QR (device-code flow, Trust=0).

Valide modules/oauth_qr.py (GAIA_TEST_MODE=1 → simulation) :
  1. status() liste providers + trust=device-code.
  2. request_device_code("google") → ok + user_code + verification_url.
  3. request_device_code("unknown") → refusé.
  4. generate_qr_png() → path créé (fichier existe).
  5. poll_token() → token_stored True (simulé).
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ["GAIA_TEST_MODE"] = "1"
os.environ["PYTHONPATH"] = ""

ROOT = Path(r"C:/Users/sangoku/Documents/Gaia-Opal-Work")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, f"{ROOT}/core")


def test_status():
    from modules import oauth_qr as oq
    s = oq.status()
    assert s["ok"] is True
    assert "google" in s["providers"]
    assert "microsoft" in s["providers"]
    assert "device-code" in s["trust"]


def test_request_device_code():
    from modules import oauth_qr as oq
    r = oq.request_device_code("google")
    assert r["ok"] is True
    assert "user_code" in r
    assert "verification_url" in r
    assert r["provider"] == "google"


def test_request_unknown():
    from modules import oauth_qr as oq
    r = oq.request_device_code("unknown")
    assert r["ok"] is False


def test_generate_qr():
    from modules import oauth_qr as oq
    r = oq.generate_qr_png("ABCD-EFGH", "https://google.com/device", "test_qr.png")
    assert r["ok"] is True
    assert Path(r["path"]).exists()


def test_poll_token():
    from modules import oauth_qr as oq
    r = oq.poll_token("google", "sim_device_123", interval=1)
    assert r["ok"] is True
    assert r["token_stored"] is True
    assert r["provider"] == "google"


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
