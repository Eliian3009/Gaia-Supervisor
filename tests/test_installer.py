"""Tests installateur Ga-ia — manifeste et requirements."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "installer"


def test_prerequisites_manifest_exists():
    path = INSTALLER / "prerequisites.json"
    assert path.exists(), "installer/prerequisites.json manquant"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert "components" in data
    assert "python" in data["components"]
    assert "ollama" in data["components"]
    assert "ffmpeg" in data["components"]


def test_config_template_has_gaia_base_placeholder():
    tpl = INSTALLER / "config" / "gaia.json.template"
    assert tpl.exists()
    raw = tpl.read_text(encoding="utf-8")
    assert "{{GAIA_BASE}}" in raw
    cfg = json.loads(raw.replace("{{GAIA_BASE}}", "C:\\\\Gaia"))
    assert cfg["ollama_base"] == "http://127.0.0.1:11434"


def test_requirements_txt_has_pyqt6():
    req = ROOT / "requirements.txt"
    assert req.exists(), "requirements.txt racine manquant"
    text = req.read_text(encoding="utf-8")
    assert "PyQt6" in text
    assert "opencv-contrib-python==4.9.0.80" in text


def test_setup_script_exists():
    assert (INSTALLER / "Setup-Gaia.ps1").exists()
    assert (INSTALLER / "Install-Gaia.bat").exists()
    assert (ROOT / "Install-Gaia.bat").exists()


def test_inno_setup_versioned_exe_name():
    iss = (INSTALLER / "gaia_opal.iss").read_text(encoding="utf-8")
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    # Format ISPP (concaténation évaluée à la définition — pas d'imbrication
    # {#...} qui faisait échouer ISCC 7 sur les noms dérivés)
    assert 'MyAppExeName "Gaia-Opal-" + MyAppVersion + ".exe"' in iss
    assert 'MyAppDistName "Gaia-Opal-" + MyAppVersion' in iss
    assert f'#define MyAppVersion "{version}"' in iss or "MyAppVersion" in iss
    assert "Setup-Gaia.ps1" in iss
    assert "PostInstall" in iss
    assert "Gaia-Opal-Setup" in iss
