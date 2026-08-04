"""Gaialyzer doit être clean (0 failure) — y compris avec root relatif."""
from pathlib import Path

from kernel.audit import Gaialyzer


def test_gaialyzer_clean_relative_and_absolute():
    root = Path(__file__).resolve().parents[1]
    for target in (str(root), "."):
        # "." only valid when cwd is repo root (pytest runs from root)
        if target == ".":
            import os

            os.chdir(root)
        g = Gaialyzer(target)
        clean = g.run()
        assert clean, f"failures={g.failures} warnings={g.warnings}"
        assert g.failures == []
        assert len(g.warnings) == 0
