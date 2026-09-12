"""Import Linux-safe de modules.image_generator (pas de mkdir Windows en dur)."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT / "core"))


def test_image_generator_imports_without_windows_output_mkdir():
    """Le module ne doit pas planter si C:/Users/sangoku/... n'existe pas."""
    import modules.image_generator as ig

    assert ig.OUTPUT_DIR.exists(), ig.OUTPUT_DIR
    assert "sangoku" not in str(ig.OUTPUT_DIR).replace("\\", "/").lower()
    from modules.image_generator import ImageGenerator

    gen = ImageGenerator()
    assert gen.is_available() is False or Path(ig.COMFYUI_VENV_PY).exists()


@pytest.mark.skipif(sys.platform == "win32", reason="régression Linux mkdir parents")
def test_image_generator_output_dir_uses_gaia_base():
    import gaia_common as gc
    import modules.image_generator as ig

    base = Path(gc.cfg("base")).resolve()
    out = Path(ig.OUTPUT_DIR).resolve()
    assert base == out or base in out.parents, (base, out)
