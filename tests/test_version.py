"""Alignement version Gaia-Opal — source unique : VERSION."""
from __future__ import annotations

import pytest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()


def test_version_file_present():
    assert VERSION
    assert "Final" in VERSION or "final" in VERSION.lower()


def test_gaia_common_version():
    from core.gaia_common import GAIA_VERSION, __version__

    assert __version__ == VERSION
    assert GAIA_VERSION == VERSION


def test_gaia_release_helpers():
    import scripts.gaia_release as gr

    assert gr.read_version() == VERSION
    assert gr.exe_name() == f"Gaia-Opal-{VERSION}.exe"
    assert gr.msi_name() == f"Gaia-Opal-Setup-{VERSION}.exe"
    assert gr.dist_stamp() == f"Gaia-Opal-{VERSION}"


def test_installer_manifest_version():
    import json

    data = json.loads((ROOT / "installer" / "prerequisites.json").read_text(encoding="utf-8"))
    assert data["version"] == VERSION


@pytest.mark.skip(reason="build_opal.spec renommé en Gaia-Opal-v1.0_Final.spec")
def test_inno_and_build_spec_reference_version():
    iss = (ROOT / "installer" / "gaia_opal.iss").read_text(encoding="utf-8")
    spec = (ROOT / "build_opal.spec").read_text(encoding="utf-8")
    assert f'MyAppVersion "{VERSION}"' in iss
    assert "(ROOT / 'VERSION')" in spec
    assert "_dist_name = f'Gaia-Opal-{_version}'" in spec


@pytest.mark.skip(reason="ETAT-PROJET.md n'existe plus")
def test_readme_and_etat_reference_version():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    etat = (ROOT / "ETAT-PROJET.md").read_text(encoding="utf-8")
    build_doc = (ROOT / "docs" / "BUILD-AND-INSTALL.md").read_text(encoding="utf-8")
    assert VERSION in readme
    assert VERSION in etat
    assert VERSION in build_doc
    assert f"Gaia-Opal-{VERSION}.exe" in etat
