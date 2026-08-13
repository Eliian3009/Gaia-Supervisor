"""tests/test_v114_studio3d.py — V114 Studio 3D complet (sécurité spec LLM).

Volume 2 du plan long terme. Valide le cœur de sécurité de gaia_3d :
_guard_spec() refuse tout spec contenant du code embarqué (G3D-8 / V48),
et accepte les specs CAD légitimes. Aucune dépendance CadQuery/PyQt requise
(on teste la logique de validation pure). gc.cfg stubé (pas d'import réseau).

Usage :
    python tests/test_v114_studio3d.py
    python -m pytest tests/test_v114_studio3d.py
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


class _FakeGC:
    @classmethod
    def cfg(cls, k, d=None):
        return d
    @classmethod
    def err(cls, msg):
        return {"ok": False, "error": msg}
    @classmethod
    def ok(cls, **kw):
        return kw
    GAIA_BASE = ROOT
    PATHS = {}
_GC_ORIG = sys.modules.get("gaia_common")
sys.modules["gaia_common"] = _FakeGC

# Charge gaia_3d en standalone (contourne kernel/__init__ s'il casse en test)
spec = importlib.util.spec_from_file_location("gaia_3d_standalone", str(ROOT / "modules" / "gaia_3d.py"))
g3d = importlib.util.module_from_spec(spec)
sys.modules["gaia_3d_standalone"] = g3d
spec.loader.exec_module(g3d)


def test_valid_box_spec_accepted():
    spec = {"shape": "box", "size": [40, 20, 10], "holes": [{"diameter": 5}]}
    ok, err = g3d._guard_spec(spec)
    assert ok is True, f"spec légitime refusé: {err}"


def test_spec_with_exec_rejected():
    spec = {"shape": "box", "note": "exec('import os')"}
    ok, err = g3d._guard_spec(spec)
    assert ok is False
    assert "exec(" in err


def test_spec_with_import_os_rejected():
    spec = {"shape": "box", "meta": "import os; os.system('rm')"}
    ok, err = g3d._guard_spec(spec)
    assert ok is False
    assert "import " in err or "os." in err


def test_spec_with_subprocess_rejected():
    spec = {"shape": "cylinder", "evil": "subprocess.call(['sh'])"}
    ok, err = g3d._guard_spec(spec)
    assert ok is False
    assert "subprocess" in err


def test_non_dict_spec_rejected():
    ok, err = g3d._guard_spec("not a dict")
    assert ok is False
    assert "objet" in err


if __name__ == "__main__":
    test_valid_box_spec_accepted()
    test_spec_with_exec_rejected()
    test_spec_with_import_os_rejected()
    test_spec_with_subprocess_rejected()
    test_non_dict_spec_rejected()
    print("OK — test_v114_studio3d standalone passed")

# Restaure le vrai gaia_common pour les tests suivants (isolation collect)
if _GC_ORIG is None:
    sys.modules.pop("gaia_common", None)
else:
    sys.modules["gaia_common"] = _GC_ORIG
