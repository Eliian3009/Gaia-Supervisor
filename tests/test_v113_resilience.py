"""tests/test_v113_resilience.py — V113 résilience offline renforcée (Edge Farm).

Volume 2 du plan long terme. Valide que offline_resilience.mode() devient
'degraded' (et non 'offline') quand le nœud compute Ollama tombe MAIS un autre
nœud du cluster (Mini-PC head) reste en ligne avec Ollama — grâce au
NodeRegistry V110 (cluster_available). Aucun réseau réel.

Usage :
    python tests/test_v113_resilience.py
    python -m pytest tests/test_v113_resilience.py
"""
from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


class _FakeGC:
    @classmethod
    def cfg(cls, k, d=None):
        # hôte injoignable -> is_online() échoue (simule réseau externe KO)
        if k == "ollama_host":
            return "10.255.255.1"
        return d
sys.modules.setdefault("gaia_common", _FakeGC)


# --- stub kernel.node : compute DOWN, head UP+Ollama (injecté avant offline_resilience) ---
_NODE_STUB = """
import sys
from dataclasses import dataclass, field
from enum import Enum
from typing import List

class NodeRole(Enum):
    HEAD="head"; COMPUTE="compute"; UNKNOWN="unknown"
class NodeState(Enum):
    ONLINE="online"; OFFLINE="offline"; UNKNOWN="unknown"; DEGRADED="degraded"

@dataclass
class NodeCapabilities:
    ollama: bool = False

@dataclass
class Node:
    name: str
    role: NodeRole = NodeRole.UNKNOWN
    state: NodeState = NodeState.UNKNOWN
    capabilities: NodeCapabilities = field(default_factory=NodeCapabilities)
    def is_online(self): return self.state == NodeState.ONLINE

class NodeRegistry:
    def __init__(self): self._nodes = {}
    def configure_defaults(self): pass
    def online(self): return [n for n in self._nodes.values() if n.is_online()]
    def add_node(self, *a, **k): pass

_reg = NodeRegistry()
c = Node("pc-puissance", NodeRole.COMPUTE, NodeState.OFFLINE, NodeCapabilities(ollama=True))
h = Node("mini-pc", NodeRole.HEAD, NodeState.ONLINE, NodeCapabilities(ollama=True))
_reg._nodes[c.name] = c
_reg._nodes[h.name] = h
def get_node_registry(): return _reg
"""

_kernel_pkg = types.ModuleType("kernel")
_node_mod = importlib.util.module_from_spec(
    importlib.util.spec_from_loader("kernel.node", loader=None)
)
sys.modules["kernel.node"] = _node_mod   # ENREGISTRER AVANT exec (dataclass __module__)
exec(compile(_NODE_STUB, "kernel.node", "exec"), _node_mod.__dict__)
_kernel_pkg.node = _node_mod
sys.modules.setdefault("kernel", _kernel_pkg)

import core.offline_resilience as res


def test_forced_offline():
    import os
    os.environ["GAIA_OFFLINE"] = "1"
    try:
        assert res.mode() == "offline"
    finally:
        os.environ.pop("GAIA_OFFLINE", None)


def test_cluster_degraded_when_compute_down():
    # compute DOWN mais head UP+Ollama -> mode = degraded (V113)
    assert res.mode() == "degraded", f"attendu degraded, got {res.mode()}"


def test_cluster_available_true():
    assert res.cluster_available() is True


def test_feature_flags_degraded():
    flags = res.feature_flags()
    assert flags["llm_local"] is True


def test_guard_no_crash():
    assert res.guard(lambda: 1 / 0, fallback="err") == "err"


if __name__ == "__main__":
    test_forced_offline()
    test_cluster_degraded_when_compute_down()
    test_cluster_available_true()
    test_feature_flags_degraded()
    test_guard_no_crash()
    print("OK — test_v113_resilience standalone passed")
