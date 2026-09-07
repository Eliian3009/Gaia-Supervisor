"""conftest.py — Fixtures partagées pour tous les tests."""
from __future__ import annotations

import tempfile
from pathlib import Path

import pytest


@pytest.fixture
def temp_dir():
    """Crée un dossier temporaire."""
    with tempfile.TemporaryDirectory() as d:
        yield Path(d)


@pytest.fixture
def sample_image():
    """Crée une image de test."""
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as f:
        f.write(b"\xff\xd8\xff\xe0" + b"\x00" * 1000)
        f.flush()
        yield f.name


@pytest.fixture
def sample_audio():
    """Crée un fichier audio de test."""
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        f.write(b"RIFF" + b"\x00" * 1000)
        f.flush()
        yield f.name


@pytest.fixture
def mock_env_vars():
    """Variables d'environnement pour les tests."""
    import os
    os.environ["GAIA_TEST_MODE"] = "1"
    os.environ["GAIA_STANDALONE"] = "1"
    yield
    os.environ.pop("GAIA_TEST_MODE", None)
    os.environ.pop("GAIA_STANDALONE", None)