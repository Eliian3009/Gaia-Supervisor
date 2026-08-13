"""
tests/test_v230_vision_3d.py — V230 : Interface 3D webcam (vision agentique).

Valide modules/vision_3d.py (GAIA_TEST_MODE=1 → simulation) :
  1. status() liste camera_source + net Mesh.
  2. capture_frame() simulé → ok + width/height.
  3. detect_objects() simulé → objects non vide + confiance.
  4. generate_3d_points() → points avec x/y/z + label.
  5. render_scene() → frame + objects + points_3d + at.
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
    from modules import vision_3d as v3
    s = v3.status()
    assert s["ok"] is True
    assert s["module"] == "vision_3d.py"
    assert "frigate" in s["camera_source"] or "webcam" in s["camera_source"]


def test_capture_frame():
    from modules import vision_3d as v3
    r = v3.capture_frame()
    assert r["ok"] is True
    assert r["width"] > 0
    assert r["height"] > 0


def test_detect_objects():
    from modules import vision_3d as v3
    r = v3.detect_objects(1)
    assert r["ok"] is True
    assert len(r["objects"]) >= 1
    assert "confidence" in r["objects"][0]


def test_generate_3d_points():
    from modules import vision_3d as v3
    objs = [{"label": "person", "confidence": 0.9, "bbox": [0, 0, 100, 100]}]
    pts = v3.generate_3d_points(objs)
    assert len(pts) == 1
    assert "x" in pts[0] and "y" in pts[0] and "z" in pts[0]
    assert pts[0]["label"] == "person"


def test_render_scene():
    from modules import vision_3d as v3
    r = v3.render_scene()
    assert r["ok"] is True
    assert "frame" in r
    assert "objects" in r
    assert "points_3d" in r
    assert "at" in r


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
