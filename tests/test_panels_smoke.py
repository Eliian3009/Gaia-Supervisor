"""Smoke test des panneaux apps/*/panel.py.

Cycle TDD (Red -> Green) guide par les skills :
- clean-code : aucun panneau ne doit avoir un import casse / code mort
  bloquant l'import du module.
- solid (D) : les panneaux ne doivent PAS importer directement des modules
  metier fragiles au top-level (ex: cv2/torch) ; l'execution passe par
  call_tool() (fallback tolerant dans apps/base.py).
- kiss : 1 test simple de smoke, pas de mock lourd.

RED attendu : si un panneau a un import top-level cassant, le test echoue.
GREEN : tous les panneaux s'importent ; aucun import cv2/torch au top-level.
"""
import os
import sys
import importlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "core"), str(ROOT / "modules")):
    if os.path.isdir(p) and p not in sys.path:
        sys.path.insert(0, p)
os.environ.pop("GAIA_BASE", None)

APPS_DIR = ROOT / "apps"


def _panel_modules():
    mods = []
    for d in sorted(APPS_DIR.iterdir()):
        panel = d / "panel.py"
        if d.is_dir() and panel.exists():
            mods.append((f"apps.{d.name}.panel", d.name))
    return mods


def test_all_panels_importable():
    """RED->GREEN : chaque panel.py s'importe sans erreur."""
    failed = []
    for mod_name, app in _panel_modules():
        try:
            importlib.import_module(mod_name)
        except Exception as e:  # noqa: BLE001 - on capture tout pour le smoke
            failed.append(f"{app}: {type(e).__name__}: {e}")
    assert not failed, "Panels non importables:\n" + "\n".join(failed)


def test_no_top_level_cv2_torch_in_panels():
    """SOLID/pitfall Gaia : pas d'import cv2/torch au top-level d'un panneau
    (l'EXE gelé exclut ces libs -> crash natif 0xC0000374)."""
    import ast

    offenders = []
    for d in sorted(APPS_DIR.iterdir()):
        panel = d / "panel.py"
        if not (d.is_dir() and panel.exists()):
            continue
        tree = ast.parse(panel.read_text(encoding="utf-8", errors="replace"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.split(".")[0] in ("cv2", "torch"):
                        offenders.append(f"{d.name}: import {alias.name} (top-level)")
            elif isinstance(node, ast.ImportFrom):
                if node.module and node.module.split(".")[0] in ("cv2", "torch"):
                    offenders.append(f"{d.name}: from {node.module} (top-level)")
    assert not offenders, "Imports cv2/torch au top-level:\n" + "\n".join(offenders)


if __name__ == "__main__":
    import pytest
    raise SystemExit(pytest.main([__file__, "-v"]))
