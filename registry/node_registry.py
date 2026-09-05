# NodeRegistry — Topologie officielle du reseau Gaia-OS.
#
# Topologie minimale et contrôlée : exactly 2 nœuds.
# Aucun autre nœud (tablet, iPhone, Omarchy) n'est un nœud canonique.
#
# TRUST=0 : pas de découverte automatique, pas de trust implicite entre nœuds.
# Chaque nœud connaît l'autre par adresse IP explicite.
#
# Architecture :
#   - Node A : PC Puissance (10.0.0.1, RTX 4070Ti, Ollama)
#   - Node B : Mini PC (10.0.0.2, Ryzen9, Ollama)
#
# Connexion : RJ45 direct entre les deux machines.
# Protocole : NATS (bus/client.py) via leaf_connect.py.

from dataclasses import dataclass, field
from typing import Optional
import logging

logger = logging.getLogger("node_registry")


# ─── Types ──────────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class NodeSpec:
    """Spécification immutable d'un nœud du réseau."""
    node_id: str          # identifiant court (ex: "node_a")
    hostname: str         # nom d'hôte ou label humain
    ip: str               # adresse IPv4 (format "x.x.x.x")
    role: str             # rôle fonctionnel (ex: "compute", "inference")
    capabilites: frozenset = frozenset()  # capacités (edge, ollama, bus, storage)
    is_canonical: bool = True             # True = nœud officiel du réseau Gaia


@dataclass
class NodeRegistry:
    """Registre des nœuds connus du réseau.

    Peut contenir des nœuds non-canoniques (legacy/découverte) mais ils
    sont explicitement marqués et n'ont pas de privilèges.
    """
    nodes: dict[str, NodeSpec] = field(default_factory=dict)

    # ── Nœuds canoniques (immuables — définis ici, pas découverts) ──────────

    CANONICAL_A: NodeSpec = NodeSpec(
        node_id="node_a",
        hostname="pc-puissance",
        ip="10.0.0.1",
        role="compute",
        capabilites=frozenset(["ollama", "edge", "bus", "storage"]),
    )

    CANONICAL_B: NodeSpec = NodeSpec(
        node_id="node_b",
        hostname="mini-pc",
        ip="10.0.0.2",
        role="compute",
        capabilites=frozenset(["ollama", "edge", "bus"]),
    )

    def __post_init__(self):
        """Valider la topologie à 2 nœuds exactement."""
        self.nodes["node_a"] = self.CANONICAL_A
        self.nodes["node_b"] = self.CANONICAL_B
        self._audit_topology()

    def _audit_topology(self) -> None:
        """Vérifier que la topologie est conforme (2 nœuds canoniques)."""
        canonicals = [n for n in self.nodes.values() if n.is_canonical]
        if len(canonicals) != 2:
            logger.warning(
                "Topologie Gaia non conforme : %d nœuds canoniques (attendu 2). "
                "Topology risk: topology-drift.",
                len(canonicals)
            )
        # Vérifier que les IPs sont bien dans le sous-réseau 10.0.0.0/24
        for node in canonicals:
            if not node.ip.startswith("10.0.0."):
                logger.warning(
                    "Nœud %s hors sous-réseau attendu : %s",
                    node.node_id, node.ip
                )

    def get_node(self, node_id: str) -> Optional[NodeSpec]:
        """Récupérer un nœud par son identifiant."""
        return self.nodes.get(node_id)

    def get_canonical_nodes(self) -> list[NodeSpec]:
        """Retourner la liste des nœuds canoniques (2 nœuds exactement)."""
        return [n for n in self.nodes.values() if n.is_canonical]

    def is_canonical(self, node_id: str) -> bool:
        """Vérifier si un nœud est un nœud canonique du réseau."""
        node = self.nodes.get(node_id)
        return node is not None and node.is_canonical

    def resolve_by_ip(self, ip: str) -> Optional[NodeSpec]:
        """Résoudre un nœud par son adresse IP."""
        for node in self.nodes.values():
            if node.ip == ip:
                return node
        return None

    def summary(self) -> str:
        """Résumé textuel de la topologie pour affichage/utilisation."""
        lines = [
            "=== NodeRegistry — Topologie Gaia-OS ===",
            f"{'ID':<10} {'Hostname':<16} {'IP':<12} {'Rôle':<12} {'Canonique':<10} {'Capabilités'}",
            "-" * 90,
        ]
        for node in self.nodes.values():
            canon = "✅" if node.is_canonical else "⚠️"
            caps = ", ".join(sorted(node.capabilites)) if node.capabilites else "—"
            lines.append(
                f"{node.node_id:<10} {node.hostname:<16} {node.ip:<12} "
                f"{node.role:<12} {canon:<10} {caps}"
            )
        lines.append("-" * 90)
        lines.append(f"Nœuds canoniques : {len(self.get_canonical_nodes())} / 2")
        return "\n".join(lines)


# ─── Singleton / point d'entrée ────────────────────────────────────────────────

_REGISTRY: Optional[NodeRegistry] = None


def get_registry() -> NodeRegistry:
    """Retourner le registre des nœuds (singleton)."""
    global _REGISTRY
    if _REGISTRY is None:
        _REGISTRY = NodeRegistry()
    return _REGISTRY


def reset_registry() -> None:
    """Réinitialiser le registre (utile pour les tests)."""
    global _REGISTRY
    _REGISTRY = None


# ─── Validation à l'import (vérification rapide) ───────────────────────────────

if __name__ == "__main__":
    reg = get_registry()
    print(reg.summary())
    print()

    # Vérifications de base
    canon = reg.get_canonical_nodes()
    assert len(canon) == 2, f"Attendu 2 nœuds canoniques, obtenu {len(canon)}"
    assert canon[0].node_id == "node_a"
    assert canon[1].node_id == "node_b"
    assert canon[0].ip == "10.0.0.1"
    assert canon[1].ip == "10.0.0.2"

    # Test de résolution
    node_a = reg.get_node("node_a")
    assert node_a is not None
    assert node_a.hostname == "pc-puissance"
    assert reg.is_canonical("node_a") is True
    assert reg.is_canonical("node_b") is True

    # Test par IP
    by_ip = reg.resolve_by_ip("10.0.0.1")
    assert by_ip is not None
    assert by_ip.node_id == "node_a"

    print("✅ Toutes les validations de NodeRegistry passent.")
