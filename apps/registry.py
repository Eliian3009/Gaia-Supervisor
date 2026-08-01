"""apps/registry.py — Registre d'applications Gaia-OS.

Mappe les outils du ToolRegistry vers des APPLICATIONS logiques
(fonctionnalités métier), groupées par famille. Chaque app expose :
  - id, nom, icône, description, famille
  - outils: liste des noms d'outils du ToolRegistry qu'elle utilise
  - entry: point d'entrée (commande Ga-ia ou panneau)

Source unique de vérité pour la définition des apps.
Le ToolRegistry live (kernel.tool.get_tool_registry()) valide l'existence des outils.
"""

from __future__ import annotations

import logging
from functools import lru_cache
from types import MappingProxyType
from typing import TYPE_CHECKING, Optional, TypedDict

if TYPE_CHECKING:
    from kernel.tool import ToolRegistry

logger = logging.getLogger(__name__)


class AppDict(TypedDict):
    """Schéma d'une application Gaia."""
    id: str
    nom: str
    icone: str
    famille: str
    description: str
    outils: tuple[str, ...]
    entry: str


# ── Définition des 20 applications (regroupement outils -> apps) ──────────
# Chaque app référence des outils existants dans le ToolRegistry.
# Descriptions sans IP/chemin en dur (config centralisée via gaia_common.cfg).
_RAW_APPS: tuple[AppDict, ...] = (
    {
        "id": "scanner_intrus",
        "nom": "Scanner Intrus",
        "icone": "🛡️",
        "famille": "Sécurité & Réseau",
        "description": "Détecte les appareils inconnus sur le LAN et alerte en cas d'intrusion. "
                       "Identifie, marque les connus, notifie.",
        "outils": ("intrusions", "identify_device", "mark_known", "connected_devices", "notify", "intrusion_event"),
        "entry": "!<intrusions>",
    },
    {
        "id": "gardien_wifi",
        "nom": "Gardien Wi-Fi",
        "icone": "📶",
        "famille": "Sécurité & Réseau",
        "description": "Connexion/déconnexion auto et monitoring du lien filaire/Wi-Fi "
                       "entre les nœuds du cluster.",
        "outils": ("wifi_connect", "connected_devices", "load_nodes"),
        "entry": "réseau",
    },
    {
        "id": "maillage_cluster",
        "nom": "Maillage Cluster",
        "icone": "🕸️",
        "famille": "Sécurité & Réseau",
        "description": "Supervise les nœuds du cluster et répartit les tâches selon leurs capacités.",
        "outils": ("Mesh", "load_nodes", "router_dispatch"),
        "entry": "cluster",
    },
    {
        "id": "auditeur_code",
        "nom": "Auditeur de Code Gaia",
        "icone": "🔍",
        "famille": "Sécurité & Réseau",
        "description": "Vérifie la conformité d'un module aux conventions Gaia "
                       "avant commit (gaialyzer).",
        "outils": ("gaialyzer",),
        "entry": "!<gaialyzer>",
    },
    {
        "id": "portier_intelligent",
        "nom": "Portier Intelligent",
        "icone": "👁️",
        "famille": "Vision & Présence",
        "description": "Reconnaissance faciale + alerte 'qui est là' avec archive des visages.",
        "outils": ("mcp_face_recognize", "PresenceTracker", "list_archive", "scan", "list_cameras"),
        "entry": "visage",
    },
    {
        "id": "presence_proactive",
        "nom": "Présence Proactive",
        "icone": "🚪",
        "famille": "Vision & Présence",
        "description": "Suit les entrées/sorties et notifie selon les évènements de présence.",
        "outils": ("entry_event", "exit_event", "intrusion_event", "PresenceTracker", "notify"),
        "entry": "présence",
    },
    {
        "id": "archiviste_visage",
        "nom": "Archiviste Visage",
        "icone": "🗂️",
        "famille": "Vision & Présence",
        "description": "Consolide les visages capturés en profils nommés et sauvegarde.",
        "outils": ("consolidate_from_frame", "backup", "list_archive"),
        "entry": "!<consolidate_from_frame>",
    },
    {
        "id": "supervision_cameras",
        "nom": "Supervision Caméras",
        "icone": "🎥",
        "famille": "Vision & Présence",
        "description": "Liste et contrôle les caméras disponibles, scan des flux.",
        "outils": ("list_cameras", "scan", "recommended_threshold", "is_recommended_applied"),
        "entry": "caméras",
    },
    {
        "id": "gaia_autonome",
        "nom": "Ga-ia Autonome",
        "icone": "🤖",
        "famille": "Agent & Autonomie",
        "description": "Boucle O-R-A-V (Observer/Raisonner/Agir/Vérifier) avec plan auto "
                       "et raisonnement structuré.",
        "outils": ("GaiaAgentLoop", "Observation", "Plan", "Action", "GaiaMCPClient"),
        "entry": "autonome",
    },
    {
        "id": "juge_auto_eval",
        "nom": "Juge Auto-Éval",
        "icone": "⚖️",
        "famille": "Agent & Autonomie",
        "description": "Évalue la qualité des réponses (rag_judge) et auto-corrige.",
        "outils": ("GaiaAgentLoop", "Observation"),
        "entry": "éval",
    },
    {
        "id": "delegation_mcp",
        "nom": "Délégation MCP",
        "icone": "🔗",
        "famille": "Agent & Autonomie",
        "description": "Appelle des outils externes via le client MCP et recherche RAG.",
        "outils": ("GaiaMCPClient", "mcp_rag_search", "mcp_face_recognize"),
        "entry": "mcp",
    },
    {
        "id": "redacteur_email",
        "nom": "Rédacteur Email",
        "icone": "✉️",
        "famille": "Communication & Email",
        "description": "Brouillon + envoi sécurisé OAuth (Gmail/Live) avec credentials chiffrés.",
        "outils": ("draft", "confirm_send", "save_credentials", "test_connection", "delete_message"),
        "entry": "email",
    },
    {
        "id": "gestionnaire_boite",
        "nom": "Gestionnaire Boîte",
        "icone": "📨",
        "famille": "Communication & Email",
        "description": "Supprime, archive et organise les messages email.",
        "outils": ("delete_message", "confirm_send", "draft"),
        "entry": "boîte",
    },
    {
        "id": "generateur_reves",
        "nom": "Générateur de Rêves",
        "icone": "💭",
        "famille": "Créatif & Rêves",
        "description": "Cycles oniriques générés depuis la mémoire et le narratif.",
        "outils": ("dream_cycle", "dream_all", "dream_last", "NarrativeEngine", "append"),
        "entry": "rêve",
    },
    {
        "id": "illustrateur_reve",
        "nom": "Illustrateur",
        "icone": "🎨",
        "famille": "Créatif & Rêves",
        "description": "Génère une image à partir d'un rêve ou d'un prompt narratif.",
        "outils": ("illustrate", "dream_last"),
        "entry": "illustre",
    },
    {
        "id": "moteur_narratif",
        "nom": "Moteur Narratif",
        "icone": "📖",
        "famille": "Créatif & Rêves",
        "description": "Worlds/characters/locations pour RPG, fiction ou jeu de rôle.",
        "outils": ("WorldState", "Character", "Location", "WorldEvent", "NarrativeEngine"),
        "entry": "histoire",
    },
    {
        "id": "assistant_code",
        "nom": "Assistant Code",
        "icone": "💻",
        "famille": "Code & Dev",
        "description": "Génère du code via LLM à partir d'une demande naturelle.",
        "outils": ("gen_code", "GaiaStandardizer"),
        "entry": "code",
    },
    {
        "id": "standardiseur_auto",
        "nom": "Standardiseur Auto",
        "icone": "📐",
        "famille": "Code & Dev",
        "description": "Normalise un fichier/projet selon les conventions Gaia "
                       "(détecte les violations, propose des fixes).",
        "outils": ("GaiaStandardizer", "standardize_file", "standardize_project", "Violation"),
        "entry": "!<standardize_project>",
    },
    {
        "id": "diagnostiqueur",
        "nom": "Diagnostiqueur",
        "icone": "🩺",
        "famille": "Système & Énergie",
        "description": "Santé disque/CPU/service + gestion de la fenêtre de contexte LLM.",
        "outils": ("diagnose", "ContextWindowManager", "toggle"),
        "entry": "santé",
    },
    {
        "id": "autonomie_energie",
        "nom": "Autonomie Énergie",
        "icone": "🔋",
        "famille": "Système & Énergie",
        "description": "Profil basse conso + bascule hors-ligne pour fonctionner sans le réseau.",
        "outils": ("EnergyAutonomyManager", "EnergyProfile", "toggle"),
        "entry": "énergie",
    },
    {
        "id": "coffre_fort",
        "nom": "Coffre-fort Vault",
        "icone": "🔐",
        "famille": "Système & Énergie",
        "description": "Sauvegarde et vérifie l'intégrité du vault Gaia (mémoire, config, modèles).",
        "outils": ("BackupManager", "verify_backup", "SupervisorState"),
        "entry": "sauvegarde",
    },
    {
        "id": "code_explorer",
        "nom": "Code Explorer",
        "icone": "🔎",
        "famille": "Recherche & GitHub",
        "description": "Recherche GitHub, clone/pull et analyse de repo local.",
        "outils": ("search_repos", "clone_or_pull", "parse_repo", "repo_info", "analyze_local"),
        "entry": "github",
    },
    {
        "id": "gaia_cad",
        "nom": "Gaia CAD (3D)",
        "icone": "🧊",
        "famille": "Création 3D",
        "description": "Prompt texte -> code CadQuery (sandbox) -> STL imprimable (dossier modèles configuré).",
        "outils": ("generate", "Path", "CircadianConfig"),
        "entry": "3d",
    },
)

# Validation à l'import
_REQUIRED_KEYS = {"id", "nom", "icone", "famille", "description", "outils", "entry"}
for i, app in enumerate(_RAW_APPS):
    missing = _REQUIRED_KEYS - app.keys()
    if missing:
        raise ValueError(f"App #{i} ({app.get('id', '?')}) clés manquantes: {missing}")
    if not isinstance(app["outils"], (list, tuple)):
        raise TypeError(f"App {app['id']}: 'outils' doit être une liste/tuple")

# Vue immuable exposée (MappingProxyType empêche toute mutation)
APPS: tuple[MappingProxyType[str, object], ...] = tuple(
    MappingProxyType(app) for app in _RAW_APPS
)


# ── Helpers internes ──────────────────────────────────────────────────────

@lru_cache(maxsize=1)
def _get_tool_names() -> set[str]:
    """Récupère l'ensemble des noms d'outils enregistrés (mis en cache)."""
    try:
        from kernel.tool import get_tool_registry
        registry = get_tool_registry()
        tools = registry.find()
        return {t.get("name") for t in tools if t.get("name")}
    except ImportError:
        logger.debug("kernel.tool non disponible (hors contexte Gaia)")
        return set()
    except Exception as e:  # pragma: no cover - défensif
        logger.warning("Échec lecture ToolRegistry (%s): %s", type(e).__name__, e)
        return set()


@lru_cache(maxsize=1)
def _build_familles() -> dict[str, list[str]]:
    """Construit l'index famille -> [app_id] à la demande (mis en cache)."""
    fam: dict[str, list[str]] = {}
    for app in APPS:
        fam.setdefault(app["famille"], []).append(app["id"])
    return fam


def _app_to_public(app: MappingProxyType[str, object]) -> dict:
    """Convertit l'app interne (outils en tuple) en dict public (outils en list)."""
    return {
        "id": app["id"],
        "nom": app["nom"],
        "icone": app["icone"],
        "famille": app["famille"],
        "description": app["description"],
        "outils": list(app["outils"]),
        "entry": app["entry"],
    }


# ── API publique ──────────────────────────────────────────────────────────

def get_apps(famille: Optional[str] = None) -> list[dict]:
    """Retourne les apps (toutes ou filtrées par famille). Copies indépendantes."""
    if famille:
        return [_app_to_public(a) for a in APPS if a["famille"] == famille]
    return [_app_to_public(a) for a in APPS]


def get_app(app_id: str) -> Optional[dict]:
    """Retourne l'app par son id, ou None si introuvable. Copie indépendante."""
    for a in APPS:
        if a["id"] == app_id:
            return _app_to_public(a)
    return None


def familles() -> dict[str, list[str]]:
    """Retourne l'index {famille: [app_id, ...]} (copie)."""
    # _build_familles renvoie un dict frais à chaque invalidation de cache
    return {k: list(v) for k, v in _build_familles().items()}


def count() -> int:
    """Nombre total d'applications déclarées."""
    return len(APPS)


def outils_par_app(app_id: str) -> list[str]:
    """Retourne les outils réellement présents dans le ToolRegistry pour cette app."""
    app = get_app(app_id)
    if not app:
        return []
    registered = _get_tool_names()
    if not registered:
        # Registre inaccessible : on retourne la liste déclarative (fallback)
        return list(app["outils"])
    # app["outils"] est déjà une list (via _app_to_public)
    return [o for o in app["outils"] if o in registered]


def apps_disponibles() -> list[dict]:
    """Apps dont au moins 1 outil est réellement enregistré dans le ToolRegistry."""
    registered = _get_tool_names()
    if not registered:
        return get_apps()  # copies publiques
    return [
        _app_to_public(a)
        for a in APPS
        if any(o in registered for o in a["outils"])
    ]


def clear_cache() -> None:
    """Vide les caches (outil names + familles)."""
    _get_tool_names.cache_clear()
    _build_familles.cache_clear()


if __name__ == "__main__":
    print(f"{count()} applications / {len(familles())} familles")
    for fam, ids in familles().items():
        print(f"  [{fam}] {len(ids)} apps")