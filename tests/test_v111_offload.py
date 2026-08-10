"""tests/test_v111_offload.py — V111 offload sélectif d'inférence (Edge Farm).

Volume 2 du plan long terme. Prouve que gaia_offload.route une tâche vers le
bon nœud selon sa complexité (lourd->compute/Puissance, simple->head/Mini-PC),
avec fallback silencieux si un nœud tombe. Utilise le NodeRegistry V110 (aucun
IP en dur, tout via gc.cfg). Aucun scan réseau réel.

Usage :
    python tests/test_v111_offload.py
    python -m pytest tests/test_v111_offload.py
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


class _FakeGC:
    _cfg = {"self_ip": "10.0.0.1", "self_role": "compute", "peer_ip": "10.0.0.2",
            "peer_role": "head", "self_name": "pc-puissance", "peer_name": "mini-pc",
            "ping_timeout": 0.1, "ollama_port": 11434, "nodes_state_file": "nodes.json"}

    @classmethod
    def cfg(cls, k, d=None):
        return cls._cfg.get(k, d)

    @classmethod
    def path(cls, name):
        return ROOT / "state"

    @classmethod
    def ok(cls, **kw):
        return kw


_GC_ORIG = sys.modules.get("gaia_common")
sys.modules["gaia_common"] = _FakeGC

_node_spec = importlib.util.spec_from_file_location("node_v111_t", str(ROOT / "kernel" / "node.py"))
nd = importlib.util.module_from_spec(_node_spec)
sys.modules["node_v111_t"] = nd
_node_spec.loader.exec_module(nd)

_off_spec = importlib.util.spec_from_file_location("offload_v111_t", str(ROOT / "modules" / "gaia_offload.py"))
off = importlib.util.module_from_spec(_off_spec)
sys.modules["offload_v111_t"] = off
_off_spec.loader.exec_module(off)

# Branche le registry V110 sur le module offload (simule kernel démarré)
_reg = nd.NodeRegistry()
_reg.configure_defaults()
off.get_node_registry = lambda: _reg
off.NodeRole = nd.NodeRole
off.NodeState = nd.NodeState


def _online_all():
    for n in _reg.all().values():
        n.state = nd.NodeState.ONLINE
        n.capabilities.ollama = True


def test_heavy_routes_to_compute():
    _online_all()
    b = off.select_backend("code", complexity="lourd")
    assert b == "http://10.0.0.1:11434"


def test_simple_routes_to_head():
    _online_all()
    b = off.select_backend("chat", complexity="simple")
    assert b == "http://10.0.0.2:11434"


def test_fallback_head_when_compute_down():
    _online_all()
    _reg.get("pc-puissance").state = nd.NodeState.OFFLINE
    b = off.select_backend("analyse", complexity="lourd")
    assert b == "http://10.0.0.2:11434"


def test_none_when_all_down():
    _online_all()
    _reg.get("pc-puissance").state = nd.NodeState.OFFLINE
    _reg.get("mini-pc").state = nd.NodeState.OFFLINE
    assert off.select_backend("chat") is None


def test_no_hardcoded_ip():
    src = (ROOT / "modules" / "gaia_offload.py").read_text(encoding="utf-8")
    assert "192.168" not in src


if __name__ == "__main__":
    test_heavy_routes_to_compute()
    test_simple_routes_to_head()
    test_fallback_head_when_compute_down()
    test_none_when_all_down()
    test_no_hardcoded_ip()
    print("OK — test_v111_offload standalone passed")

# Restaure le vrai gaia_common pour les tests suivants (isolation collect)
if _GC_ORIG is None:
    sys.modules.pop("gaia_common", None)
else:
    sys.modules["gaia_common"] = _GC_ORIG
