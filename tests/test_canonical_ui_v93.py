"""Entrée UI canonique = console Gaia-Opal v9.3 (plus de shells gaia_opal_v9*)."""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

VARIANT_SHELLS = (
    "gaia_opal_v9.py",
    "gaia_opal_v91.py",
    "gaia_opal_v92.py",
    "gaia_opal_v93.py",
)

# Fichiers runtime / lanceurs / docs d'entrée (pas l'archive).
RUNTIME_GLOBS = (
    "*.py",
    "core/**/*.py",
    "scripts/**/*.py",
    "scripts/**/*.bat",
    "scripts/**/*.sh",
    "docs/ENTRYPOINTS.md",
    "Lancer-GaiaOpal*.bat",
)


def test_versioned_v9_shell_files_removed():
    """Les variantes PyQt gaia_opal_v9*.py n'existent plus après promo."""
    present = [name for name in VARIANT_SHELLS if (ROOT / name).exists()]
    assert present == [], f"variantes encore présentes: {present}"


def test_boot_ui_script_is_gaia_opal_py():
    from core.opal_boot import UI_SCRIPT, ui_argv

    assert UI_SCRIPT == "gaia_opal.py"
    argv = ui_argv(sys.executable, ROOT)
    assert Path(argv[1]).name == "gaia_opal.py"


def test_lancer_bat_and_boot_point_to_gaia_opal_run():
    boot = (ROOT / "scripts" / "launchers" / "_boot.bat").read_text(encoding="utf-8")
    lancer = (ROOT / "Lancer-GaiaOpal.bat").read_text(encoding="utf-8")
    assert "gaia_opal_run.py" in boot
    assert "gaia_opal.py" in boot or "gaia_opal_run.py" in lancer
    assert "gaia_opal_v9" not in boot
    assert "gaia_opal_v9" not in lancer


def test_no_runtime_import_of_gaia_opal_v9_variants():
    hits: list[str] = []
    for pattern in RUNTIME_GLOBS:
        for path in ROOT.glob(pattern):
            if not path.is_file():
                continue
            if path.name.startswith("test_"):
                continue
            if "archive" in path.parts:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            if re.search(r"(?:from|import)\s+gaia_opal_v9", text):
                hits.append(str(path.relative_to(ROOT)))
    assert hits == [], f"imports gaia_opal_v9* restants: {hits}"


def test_gaia_opal_module_exposes_v93_console_api():
    src = (ROOT / "gaia_opal.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    defined: set[str] = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            defined.add(node.name)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    defined.add(t.id)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            defined.add(node.target.id)
    assert "GaiaOpalWindow" in defined
    assert "SIDEBAR_LABELS" in defined
    assert "WINDOW_TITLE" in defined
    assert "page_by_label" in src
    assert "setCurrentWidget" in src
    assert "Gaia-Opal v9.3 — Console IA locale" in src
