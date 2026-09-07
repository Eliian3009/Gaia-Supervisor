"""test_node_registry.py — Tests unitaires pour NodeRegistry V2.

Couvre :
- Mode 2 nœuds (défaut)
- Mode standalone (GAIA_STANDALONE=1)
- Résolution par IP
- Audit de topologie
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

# Bootstrap sys.path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from registry.node_registry import NodeRegistry, get_registry, reset_registry


class TestNodeRegistryDefault:
    """Tests mode 2 nœuds (défaut)."""
    
    def setup_method(self):
        """Réinitialiser avant chaque test."""
        reset_registry()
        os.environ.pop("GAIA_STANDALONE", None)
    
    def test_default_two_nodes(self):
        """Le mode par défaut a 2 nœuds."""
        reg = NodeRegistry()
        assert len(reg.get_canonical_nodes()) == 2
    
    def test_node_a_exists(self):
        """Le nœud A (pc-puissance) existe."""
        reg = NodeRegistry()
        node = reg.get_node("node_a")
        assert node is not None
        assert node.hostname == "pc-puissance"
        assert node.ip == "10.0.0.1"
    
    def test_node_b_exists(self):
        """Le nœud B (mini-pc) existe."""
        reg = NodeRegistry()
        node = reg.get_node("node_b")
        assert node is not None
        assert node.hostname == "mini-pc"
        assert node.ip == "10.0.0.2"
    
    def test_is_not_standalone(self):
        """Le mode par défaut n'est pas standalone."""
        reg = NodeRegistry()
        assert reg.is_standalone() is False
    
    def test_resolve_by_ip(self):
        """Résolution par IP fonctionne."""
        reg = NodeRegistry()
        node = reg.resolve_by_ip("10.0.0.1")
        assert node is not None
        assert node.node_id == "node_a"
    
    def test_is_canonical(self):
        """Les nœuds A et B sont canoniques."""
        reg = NodeRegistry()
        assert reg.is_canonical("node_a") is True
        assert reg.is_canonical("node_b") is True
    
    def test_summary(self):
        """Le résumé contient les informations clés."""
        reg = NodeRegistry()
        summary = reg.summary()
        assert "2 NŒUDS" in summary
        assert "pc-puissance" in summary
        assert "mini-pc" in summary


class TestNodeRegistryStandalone:
    """Tests mode standalone (GAIA_STANDALONE=1)."""
    
    def setup_method(self):
        """Activer le mode standalone."""
        os.environ["GAIA_STANDALONE"] = "1"
        reset_registry()
    
    def teardown_method(self):
        """Désactiver le mode standalone."""
        os.environ.pop("GAIA_STANDALONE", None)
    
    def test_standalone_one_node(self):
        """Le mode standalone a 1 nœud."""
        reg = NodeRegistry()
        assert len(reg.get_canonical_nodes()) == 1
    
    def test_standalone_node_exists(self):
        """Le nœud standalone existe."""
        reg = NodeRegistry()
        node = reg.get_node("node_standalone")
        assert node is not None
        assert node.hostname == "pc-puissance"
        assert node.ip == "127.0.0.1"
    
    def test_is_standalone(self):
        """Le mode standalone est détecté."""
        reg = NodeRegistry()
        assert reg.is_standalone() is True
    
    def test_no_node_a(self):
        """Le nœud A n'existe pas en mode standalone."""
        reg = NodeRegistry()
        assert reg.get_node("node_a") is None
    
    def test_summary_standalone(self):
        """Le résumé indique le mode standalone."""
        reg = NodeRegistry()
        summary = reg.summary()
        assert "STANDALONE" in summary
        assert "127.0.0.1" in summary


class TestNodeRegistrySingleton:
    """Tests du singleton."""
    
    def setup_method(self):
        reset_registry()
        os.environ.pop("GAIA_STANDALONE", None)
    
    def test_singleton_same_instance(self):
        """Le singleton retourne la même instance."""
        reg1 = get_registry()
        reg2 = get_registry()
        assert reg1 is reg2
    
    def test_reset_creates_new(self):
        """reset_registry crée une nouvelle instance."""
        reg1 = get_registry()
        reset_registry()
        reg2 = get_registry()
        assert reg1 is not reg2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
