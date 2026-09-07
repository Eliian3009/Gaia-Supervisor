# NodeRegistry — Topologie officielle du réseau Gaia-OS.
#
# Architecture finale Gaia-Opal V3 :
#
#   PC-Puissance (10.0.0.1)  → Windows 11 Pro → Interface Web Gaia
#   Mini-PC (10.0.0.2)       → Omarchy (Arch) → IA Centrale (Gaia-OS)
#   Tablette (10.0.0.10)     → Omarchy (Arch) → Gaia-OS (Calendrier, Météo)
#   iPhone (10.0.0.11)       → iOS 26          → Accès distant IA
#
# Modes de fonctionnement :
#   - MODE 2 NŒUDS (défaut) : PC-Puissance + Mini-PC (RJ45 direct)
#   - MODE STANDALONE (V2) : PC-Puissance uniquement (localhost)
#
# TRUST=0 : pas de découverte automatique, pas de trust implicite.
#
# Architecture 2 nœuds :
#   - Node A : PC Puissance (10.0.0.1, RTX 4070Ti, Ollama)
#   - Node B : Mini PC (10.0.0.2, Ryzen9, Ollama)
#
# Architecture standalone :
#   - Node unique : PC Puissance (127.0.0.1, RTX 4070Ti, Ollama)

from dataclasses import dataclass, field
from typing import Optional
import logging
import os

logger = logging.getLogger("node_registry")


# ─── Types ──────────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class NodeSpec:
    """Spécification immutable d'un nœud du réseau."""
    node_id: str          # identifiant court (ex: "node_a")
    hostname: str         # nom d'hôte ou label humain
    ip: str               # adresse IPv4 (format "x.x.x.x")
    role: str             # rôle fonctionnel (ex: "compute", "inference")
    capabilities: frozenset = frozenset()  # capacités (edge, ollama, bus, storage)
    is_canonical: bool = True             # True = nœud officiel du réseau Gaia


@dataclass
class NodeRegistry:
    """Registre des nœuds connus du réseau.

    Supporte 2 modes :
    - Mode 2 nœuds (défaut) : topologie classique PC + Mini-PC
    - Mode standalone (V2) : PC-Puissance uniquement (GAIA_STANDALONE=1)
    """
    nodes: dict[str, NodeSpec] = field(default_factory=dict)

    # ── Nœuds canoniques (immuables — définis ici, pas découverts) ──────────

    CANONICAL_A: NodeSpec = NodeSpec(
        node_id="node_a",
        hostname="pc-puissance",
        ip="10.0.0.1",
        role="compute",
        capabilities=frozenset(["ollama", "edge", "bus", "storage"]),
    )

    CANONICAL_B: NodeSpec = NodeSpec(
        node_id="node_b",
        hostname="mini-pc",
        ip="10.0.0.2",
        role="compute",
        capabilities=frozenset(["ollama", "edge", "bus"]),
    )

    # Nœud standalone (V2)
    CANONICAL_STANDALONE: NodeSpec = NodeSpec(
        node_id="node_standalone",
        hostname="pc-puissance",
        ip="127.0.0.1",
        role="compute",
        capabilities=frozenset(["ollama", "edge", "storage"]),
    )

    # Nœuds non-canoniques (clients)
    CLIENT_TABLETTE: NodeSpec = NodeSpec(
        node_id="client_tablette",
        hostname="tablette",
        ip="10.0.0.10",
        role="client",
        capabilities=frozenset(["display"]),
        is_canonical=False,
    )

    CLIENT_IPHONE: NodeSpec = NodeSpec(
        node_id="client_iphone",
        hostname="iphone",
        ip="10.0.0.11",
        role="client",
        capabilities=frozenset(["display", "mobile"]),
        is_canonical=False,
    )

    def __post_init__(self):
        """Initialiser la topologie selon le mode."""
        if os.environ.get("GAIA_STANDALONE", "0") == "1":
            # Mode standalone V2 : 1 nœud uniquement
            self.nodes["node_standalone"] = self.CANONICAL_STANDALONE
        else:
            # Mode 2 nœuds classique
            self.nodes["node_a"] = self.CANONICAL_A
            self.nodes["node_b"] = self.CANONICAL_B
            # Clients non-canoniques
            self.nodes["client_tablette"] = self.CLIENT_TABLETTE
            self.nodes["client_iphone"] = self.CLIENT_IPHONE
        self._audit_topology()

    def _audit_topology(self) -> None:
        """Vérifier que la topologie est conforme."""
        canonicals = [n for n in self.nodes.values() if n.is_canonical]
        is_standalone = os.environ.get("GAIA_STANDALONE", "0") == "1"

        if is_standalone:
            # Mode standalone : 1 nœud attendu
            if len(canonicals) != 1:
                logger.warning(
                    "Topologie Gaia standalone non conforme : %d nœuds canoniques (attendu 1).",
                    len(canonicals)
                )
        else:
            # Mode 2 nœuds : 2 nœuds attendus
            if len(canonicals) != 2:
                logger.warning(
                    "Topologie Gaia non conforme : %d nœuds canoniques (attendu 2).",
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
        """Retourner la liste des nœuds canoniques."""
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

    def is_standalone(self) -> bool:
        """Vérifier si on est en mode standalone."""
        return os.environ.get("GAIA_STANDALONE", "0") == "1"

    def summary(self) -> str:
        """Résumé textuel de la topologie pour affichage/utilisation."""
        lines = [
            "=== NodeRegistry — Topologie Gaia-OS ===",
            f"Mode : {'STANDALONE (V2)' if self.is_standalone() else '2 NŒUDS'}",
            f"{'ID':<16} {'Hostname':<16} {'IP':<12} {'Rôle':<12} {'Canonique':<10} {'Capabilités'}",
            "-" * 90,
        ]
        for node in self.nodes.values():
            canon = "✅" if node.is_canonical else "⚠️"
            caps = ", ".join(sorted(node.capabilities)) if node.capabilities else "—"
            lines.append(
                f"{node.node_id:<16} {node.hostname:<16} {node.ip:<12} "
                f"{node.role:<12} {canon:<10} {caps}"
            )
        lines.append("-" * 90)
        lines.append(f"Nœuds canoniques : {len(self.get_canonical_nodes())}")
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
    if reg.is_standalone():
        assert len(canon) == 1, f"Mode standalone : attendu 1 nœud, obtenu {len(canon)}"
        assert canon[0].node_id == "node_standalone"
        assert canon[0].ip == "127.0.0.1"
    else:
        assert len(canon) == 2, f"Mode 2 nœuds : attendu 2 nœuds, obtenu {len(canon)}"
        assert canon[0].node_id == "node_a"
        assert canon[1].node_id == "node_b"
        assert canon[0].ip == "10.0.0.1"
        assert canon[1].ip == "10.0.0.2"

    print("✅ Toutes les validations de NodeRegistry passent.")
