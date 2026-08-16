"""tests/test_imports.py - Verification perenne des imports/cles du projet Gaia-Supervisor.

Usage:  python -m tests.test_imports   (depuis la racine du repo, dans le venv cible)
       ou: python tests/test_imports.py

Valide SANS lancer l'app (offscreen) :
  - bootstrap importable (shim sys.path)
  - ui_cube resolvable -> ui/ui_cube.py  (bug runtime 'cube' corrige)
  - gaia_opal importable (PyQt6 requis dans le venv cible)
  - cadquery importable (dep declaree, lourde)
  - build_panel('cube') instancie sans crash

Sortie: PASS/FAIL par check + resume. Exit 1 si un check echoue.
Remplace les scripts ad-hoc hermes-verify-* (volatils) par une suite versionnee.
"""
import importlib.util
import sys
import traceback

sys.path.insert(0, "core")
import bootstrap

bootstrap._add_paths()

CHECKS = []


def chk(name, ok, detail=""):
    CHECKS.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  -- {detail}" if detail else ""))


# 1) bootstrap
chk("bootstrap importable (shim sys.path)", True)

# 2) ui_cube resolvable -> ui/ui_cube.py
spec = importlib.util.find_spec("ui_cube")
ok2 = spec is not None and spec.origin.replace("\\", "/").endswith("ui/ui_cube.py")
chk("ui_cube resolvable -> ui/ui_cube.py (bug cube corrige)", ok2,
    spec.origin if spec else "NON TROUVE")

# 3) gaia_opal importable (PyQt6 requis)
try:
    import gaia_opal  # noqa: F401
    chk("gaia_opal importable (PyQt6 present)", True)
except Exception as e:
    chk("gaia_opal importable (PyQt6 present)", False, f"{type(e).__name__}: {e}"[:120])

# 4) cadquery importable
try:
    import cadquery  # noqa: F401
    chk("cadquery importable (dep declaree)", True)
except Exception as e:
    chk("cadquery importable (dep declaree)", False, f"{type(e).__name__}: {e}"[:120])

# 5) build_panel('cube') instancie (necessite un QApplication actif en offscreen)
try:
    from PyQt6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication(["test"])
    import apps.registry as reg
    panel = reg.build_panel("cube")
    chk("build_panel('cube') instancie sans crash", True, repr(panel)[:60])
except Exception as e:
    traceback.print_exc()
    chk("build_panel('cube') instancie sans crash", False, f"{type(e).__name__}: {e}"[:120])

failed = [i for i, o in enumerate(CHECKS) if not o]
print(f"\nRESULT: {sum(CHECKS)}/{len(CHECKS)} PASS"
      + (f"  ECHEC: {failed}" if failed else "  -- tout vert"))
sys.exit(1 if failed else 0)
