"""tests/test_v110_edge_farm.py — V110 Edge Farm : registre de nœuds dynamique.

Volume 2 du plan long terme. Prouve que NodeRegistry accepte l'ajout/suppression
à chaud de nœuds RJ45, refuse les IP hors subnet (garde rj45_only), et route par
capacité (fondation V111 offload). Aucun chemin en dur, aucun scan réseau réel
(utilise un stub gaia_common).

Usage :
    python tests/test_v110_edge_farm.py
    python -m pytest tests/test_v110_edge_farm.py
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Stub gaia_common (config isolée, hors vrai dépôt)
class _FakeGC:
    _cfg = {
        "self_ip": "10.0.0.1", "self_role": "compute",
        "peer_ip": "10.0.0.2", "peer_role": "head",
        "self_name": "pc-puissance", "peer_name": "mini-pc",
        "ping_timeout": 0.1, "ollama_port": 11434, "nodes_state_file": "nodes.json",
    }
    @classmethod
    def cfg(cls, k, d=None):
        return cls._cfg.get(k, d)
    @classmethod
    def path(cls, name):
        return ROOT / "state"

_GC_ORIG = sys.modules.get("gaia_common")
sys.modules["gaia_common"] = _FakeGC

_spec = importlib.util.spec_from_file_location(
    "node_standalone_v110", str(ROOT / "kernel" / "node.py")
)
nd = importlib.util.module_from_spec(_spec)
sys.modules["node_standalone_v110"] = nd
_spec.loader.exec_module(nd)


def _registry():
    r = nd.NodeRegistry()
    r.configure_defaults()
    return r


def test_base_two_canonical_nodes():
    r = _registry()
    assert len(r.list()) == 2
    assert r.get("pc-puissance") is not None
    assert r.get("mini-pc") is not None


def test_add_remove_discovered_node():
    r = _registry()
    n3 = r.add_node("edge-3", "10.0.0.3", role="compute",
                    capabilities=nd.NodeCapabilities(ollama=True))
    assert len(r.list()) == 3
    assert n3.metadata.get("discovered") is True
    assert r.remove_node("edge-3") is True
    assert len(r.list()) == 2


def test_reject_non_rj45_ip():
    r = _registry()
    try:
        r.add_node("wifi", "192.168.1.50", role="head")
        assert False, "add_node hors subnet RJ45 aurait dû être refusé"
    except ValueError:
        pass


def test_cannot_remove_canoninal():
    r = _registry()
    try:
        r.remove_node("mini-pc")
        assert False, "retrait nœud canonique aurait dû être refusé"
    except ValueError:
        pass


def test_dispatch_by_capability():
    r = _registry()
    r.get("pc-puissance").state = nd.NodeState.ONLINE
    assert r.dispatch_by_capability("ollama").name == "pc-puissance"
    assert r.dispatch_by_capability("nonexistent_cap") is None


if __name__ == "__main__":
    test_base_two_canonical_nodes()
    test_add_remove_discovered_node()
    test_reject_non_rj45_ip()
    test_cannot_remove_canoninal()
    test_dispatch_by_capability()
    print("OK — test_v110_edge_farm standalone passed")

# Restaure le vrai gaia_common pour les tests suivants (isolation collect)
if _GC_ORIG is None:
    sys.modules.pop("gaia_common", None)
else:
    sys.modules["gaia_common"] = _GC_ORIG
