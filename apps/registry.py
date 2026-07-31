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
from typing import Optional

logger = logging.getLogger(__name__)


# ── Définition des 20 applications (regroupement outils -> apps) ──────────
# Chaque app référence des outils existants dans le ToolRegistry.
# Descriptions sans IP/chemin en dur (config centralisée via gaia_common.cfg).
APPS: list[dict] = [
    {
        "id": "scanner_intrus",
        "nom": "Scanner Intrus",
        "icone": "🛡️",
        "famille": "Sécurité & Réseau",
        "description": "Détecte les appareils inconnus sur le LAN et alerte en cas d'intrusion. "
                       "Identifie, marque les connus, notifie.",
        "outils": ["intrusions", "identify_device", "mark_known", "connected_devices", "notify", "intrusion_event"],
        "entry": "!<intrusions>",
    },
    {
        "id": "gardien_wifi",
        "nom": "Gardien Wi-Fi",
        "icone": "📶",
        "famille": "Sécurité & Réseau",
        "description": "Connexion/déconnexion auto et monitoring du lien filaire/Wi-Fi "
                       "entre les nœuds du cluster.",
        "outils": ["wifi_connect", "connected_devices", "load_nodes"],
        "entry": "réseau",
    },
    {
        "id": "maillage_cluster",
        "nom": "Maillage Cluster",
        "icone": "🕸️",
        "famille": "Sécurité & Réseau",
        "description": "Supervise les nœuds du cluster et répartit les tâches selon leurs capacités.",
        "outils": ["Mesh", "load_nodes", "router_dispatch"],
        "entry": "cluster",
    },
    {
        "id": "auditeur_code",
        "nom": "Auditeur de Code Gaia",
        "icone": "🔍",
        "famille": "Sécurité & Réseau",
        "description": "Vérifie la conformité d'un module aux conventions Gaia "
                       "avant commit (gaialyzer).",
        "outils": ["gaialyzer"],
        "entry": "!<gaialyzer>",
    },
    {
        "id": "portier_intelligent",
        "nom": "Portier Intelligent",
        "icone": "👁️",
        "famille": "Vision & Présence",
        "description": "Reconnaissance faciale + alerte 'qui est là' avec archive des visages.",
        "outils": ["mcp_face_recognize", "PresenceTracker", "list_archive", "scan", "list_cameras"],
        "entry": "visage",
    },
    {
        "id": "presence_proactive",
        "nom": "Présence Proactive",
        "icone": "🚪",
        "famille": "Vision & Présence",
        "description": "Suit les entrées/sorties et notifie selon les évènements de présence.",
        "outils": ["entry_event", "exit_event", "intrusion_event", "PresenceTracker", "notify"],
        "entry": "présence",
    },
    {
        "id": "archiviste_visage",
        "nom": "Archiviste Visage",
        "icone": "🗂️",
        "famille": "Vision & Présence",
        "description": "Consolide les visages capturés en profils nommés et sauvegarde.",
        "outils": ["consolidate_from_frame", "backup", "list_archive"],
        "entry": "!<consolidate_from_frame>",
    },
    {
        "id": "supervision_cameras",
        "nom": "Supervision Caméras",
        "icone": "🎥",
        "famille": "Vision & Présence",
        "description": "Liste et contrôle les caméras disponibles, scan des flux.",
        "outils": ["list_cameras", "scan", "recommended_threshold", "is_recommended_applied"],
        "entry": "caméras",
    },
    {
        "id": "gaia_autonome",
        "nom": "Ga-ia Autonome",
        "icone": "🤖",
        "famille": "Agent & Autonomie",
        "description": "Boucle O-R-A-V (Observer/Raisonner/Agir/Vérifier) avec plan auto "
                       "et raisonnement structuré.",
        "outils": ["GaiaAgentLoop", "Observation", "Plan", "Action", "GaiaMCPClient"],
        "entry": "autonome",
    },
    {
        "id": "juge_auto_eval",
        "nom": "Juge Auto-Éval",
        "icone": "⚖️",
        "famille": "Agent & Autonomie",
        "description": "Évalue la qualité des réponses (rag_judge) et auto-corrige.",
        "outils": ["GaiaAgentLoop", "Observation"],
        "entry": "éval",
    },
    {
        "id": "delegation_mcp",
        "nom": "Délégation MCP",
        "icone": "🔗",
        "famille": "Agent & Autonomie",
        "description": "Appelle des outils externes via le client MCP et recherche RAG.",
        "outils": ["GaiaMCPClient", "mcp_rag_search", "mcp_face_recognize"],
        "entry": "mcp",
    },
    {
        "id": "redacteur_email",
        "nom": "Rédacteur Email",
        "icone": "✉️",
        "famille": "Communication & Email",
        "description": "Brouillon + envoi sécurisé OAuth (Gmail/Live) avec credentials chiffrés.",
        "outils": ["draft", "confirm_send", "save_credentials", "test_connection", "delete_message"],
        "entry": "email",
    },
    {
        "id": "gestionnaire_boite",
        "nom": "Gestionnaire Boîte",
        "icone": "📨",
        "famille": "Communication & Email",
        "description": "Supprime, archive et organise les messages email.",
        "outils": ["delete_message", "confirm_send", "draft"],
        "entry": "boîte",
    },
    {
        "id": "generateur_reves",
        "nom": "Générateur de Rêves",
        "icone": "💭",
        "famille": "Créatif & Rêves",
        "description": "Cycles oniriques générés depuis la mémoire et le narratif.",
        "outils": ["dream_cycle", "dream_all", "dream_last", "NarrativeEngine", "append"],
        "entry": "rêve",
    },
    {
        "id": "illustrateur_reve",
        "nom": "Illustrateur",
        "icone": "🎨",
        "famille": "Créatif & Rêves",
        "description": "Génère une image à partir d'un rêve ou d'un prompt narratif.",
        "outils": ["illustrate", "dream_last"],
        "entry": "illustre",
    },
    {
        "id": "moteur_narratif",
        "nom": "Moteur Narratif",
        "icone": "📖",
        "famille": "Créatif & Rêves",
        "description": "Worlds/characters/locations pour RPG, fiction ou jeu de rôle.",
        "outils": ["WorldState", "Character", "Location", "WorldEvent", "NarrativeEngine"],
        "entry": "histoire",
    },
    {
        "id": "assistant_code",
        "nom": "Assistant Code",
        "icone": "💻",
        "famille": "Code & Dev",
        "description": "Génère du code via LLM à partir d'une demande naturelle.",
        "outils": ["gen_code", "GaiaStandardizer"],
        "entry": "code",
    },
    {
        "id": "standardiseur_auto",
        "nom": "Standardiseur Auto",
        "icone": "📐",
        "famille": "Code & Dev",
        "description": "Normalise un fichier/projet selon les conventions Gaia "
                       "(détecte les violations, propose des fixes).",
        "outils": ["GaiaStandardizer", "standardize_file", "standardize_project", "Violation"],
        "entry": "!<standardize_project>",
    },
    {
        "id": "diagnostiqueur",
        "nom": "Diagnostiqueur",
        "icone": "🩺",
        "famille": "Système & Énergie",
        "description": "Santé disque/CPU/service + gestion de la fenêtre de contexte LLM.",
        "outils": ["diagnose", "ContextWindowManager", "toggle"],
        "entry": "santé",
    },
    {
        "id": "autonomie_energie",
        "nom": "Autonomie Énergie",
        "icone": "🔋",
        "famille": "Système & Énergie",
        "description": "Profil basse conso + bascule hors-ligne pour fonctionner sans le réseau.",
        "outils": ["EnergyAutonomyManager", "EnergyProfile", "toggle"],
        "entry": "énergie",
    },
    {
        "id": "coffre_fort",
        "nom": "Coffre-fort Vault",
        "icone": "🔐",
        "famille": "Système & Énergie",
        "description": "Sauvegarde et vérifie l'intégrité du vault Gaia (mémoire, config, modèles).",
        "outils": ["BackupManager", "verify_backup", "SupervisorState"],
        "entry": "sauvegarde",
    },
    {
        "id": "code_explorer",
        "nom": "Code Explorer",
        "icone": "🔎",
        "famille": "Recherche & GitHub",
        "description": "Recherche GitHub, clone/pull et analyse de repo local.",
        "outils": ["search_repos", "clone_or_pull", "parse_repo", "repo_info", "analyze_local"],
        "entry": "github",
    },
    {
        "id": "gaia_cad",
        "nom": "Gaia CAD (3D)",
        "icone": "🧊",
        "famille": "Création 3D",
        "description": "Prompt texte -> code CadQuery (sandbox) -> STL imprimable (dossier modèles configuré).",
        "outils": ["generate", "Path", "CircadianConfig"],
        "entry": "3d",
    },
    {
        "id": "pdf_tools",
        "nom": "PDF Tools",
        "icone": "📄",
        "famille": "Productivité & Docs",
        "description": "Extraction texte/OCR, fusion, split, sécurisation et conversion images des PDF.",
        "outils": ["pdf_extract_text", "pdf_ocr", "pdf_merge", "pdf_split", "pdf_secure", "pdf_to_images", "pdf_info"],
        "entry": "pdf",
    },
    {
        "id": "agenda_smart",
        "nom": "Agenda Intelligent",
        "icone": "📅",
        "famille": "Productivité & Docs",
        "description": "Gestion complète agenda: ajout, dédup, échéances du jour, bascule tâches.",
        "outils": ["agenda_add", "agenda_dedup", "agenda_due_now", "agenda_list", "agenda_toggle", "agenda_update", "agenda_del"],
        "entry": "agenda",
    },
    {
        "id": "bluetooth_hub",
        "nom": "Bluetooth Hub",
        "icone": "🔵",
        "famille": "Système & Énergie",
        "description": "Liste/appaire/déconnecte périphériques Bluetooth (casque, enceinte, capteur).",
        "outils": ["bluetooth_devices", "bt_connect", "bt_disconnect", "list_audio_devices"],
        "entry": "bt",
    },
    {
        "id": "telemetry_profiler",
        "nom": "Télémétrie & Profil",
        "icone": "📈",
        "famille": "Système & Énergie",
        "description": "Collecte télémétrie système + gestion profils utilisateur (Présence/Veille/Custom).",
        "outils": ["TelemetryCollector", "TelemetryEvent", "ProfileManager", "ProfileConfig"],
        "entry": "telemetry",
    },
    {
        "id": "mcp_extensions",
        "nom": "MCP & Extensions",
        "icone": "🧩",
        "famille": "Agent & Autonomie",
        "description": "Gestion d'extensions (inject/run/stop) et client MCP pour outils externes.",
        "outils": ["inject_extension", "run_extension", "stop_extension", "extension_status", "get_mcp_client", "mcp_generate_response"],
        "entry": "ext",
    },
    {
        "id": "vault_query",
        "nom": "Vault Sémantique",
        "icone": "🔎",
        "famille": "Mémoire & Notes",
        "description": "Interroge le vault (mémoire RAG) et résout les chemins Gaia sécurisés.",
        "outils": ["vault_query", "resolve_gaia_file", "is_gaia_path", "safe_join"],
        "entry": "vault",
    },
    {
        "id": "video_summary",
        "nom": "Vidéo & Résumé",
        "icone": "🎬",
        "famille": "Vision & Présence",
        "description": "Analyse vidéo (scènes, détection changements) et résumé automatique.",
        "outils": ["VideoSummary", "SceneAnalysis", "VisionEngine", "VisionDetection", "detect_changes"],
        "entry": "video",
    },
    {
        "id": "workflow_loops",
        "nom": "Boucles de Travail",
        "icone": "🔁",
        "famille": "Automatisation",
        "description": "Routines automatisées (matin/soir, surveillance, autonomie) via automation/workflows.py.",
        "outils": ["routine_matin", "routine_soir", "surveillance", "autonomie_step", "start_autonomy_thread"],
        "entry": "boucles",
    },
]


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
        logger.warning("Échec lecture ToolRegistry: %s", e)
        return set()


def _build_familles() -> dict[str, list[str]]:
    """Construit l'index famille -> [app_id] à la demande."""
    fam: dict[str, list[str]] = {}
    for app in APPS:
        fam.setdefault(app["famille"], []).append(app["id"])
    return fam


# ── API publique ──────────────────────────────────────────────────────────

def get_apps(famille: Optional[str] = None) -> list[dict]:
    """Retourne les apps (toutes ou filtrées par famille)."""
    if famille:
        return [a for a in APPS if a["famille"] == famille]
    return list(APPS)


def get_app(app_id: str) -> Optional[dict]:
    """Retourne l'app par son id, ou None si introuvable."""
    for a in APPS:
        if a["id"] == app_id:
            return a
    return None


def familles() -> dict[str, list[str]]:
    """Retourne l'index {famille: [app_id, ...]}."""
    return _build_familles()


def count() -> int:
    """Nombre total d'applications déclarées."""
    return len(APPS)


def pipelines() -> list[dict]:
    """Liste des pipelines (pipes) disponibles, pour l'UI / Ga-ia."""
    try:
        from core.pipes import PIPELINES
        out = []
        for name, factory in PIPELINES.items():
            try:
                pl = factory()
                out.append({"id": name, "pipes": pl.describe()})
            except Exception:
                out.append({"id": name, "pipes": []})
        return out
    except ImportError:
        return []


def workflows() -> list[dict]:
    """Liste des boucles de travail (automation/workflows.py), pour l'UI / Ga-ia."""
    try:
        from automation.workflows import list_workflows
        return list_workflows()
    except ImportError:
        return []


def outils_par_app(app_id: str) -> list[str]:
    """Retourne les outils réellement présents dans le ToolRegistry pour cette app."""
    app = get_app(app_id)
    if not app:
        return []
    registered = _get_tool_names()
    if not registered:
        # Registre inaccessible : on retourne la liste déclarative (fallback)
        return list(app["outils"])
    return [o for o in app["outils"] if o in registered]


def apps_disponibles() -> list[dict]:
    """Apps dont au moins 1 outil est réellement enregistré dans le ToolRegistry."""
    registered = _get_tool_names()
    if not registered:
        return list(APPS)
    return [a for a in APPS if any(o in registered for o in a["outils"])]


def clear_cache() -> None:
    """Vide le cache des noms d'outils (utile après rechargement du ToolRegistry)."""
    _get_tool_names.cache_clear()


if __name__ == "__main__":
    print(f"{count()} applications / {len(familles())} familles")
    for fam, ids in familles().items():
        print(f"  [{fam}] {len(ids)} apps")