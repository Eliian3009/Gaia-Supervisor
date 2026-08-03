"""apps/tool_catalog.py — Catalogue outils→apps (depuis feat/scripts-modules-mistral) d'applications Gaia-OS.

Mappe les 133 outils du ToolRegistry vers des APPLICATIONS logiques
(fonctionnalités métier), groupées par famille. Chaque app expose :
  - id, nom, icône, description, famille
  - outils: liste des noms d'outils du ToolRegistry qu'elle utilise
  - entry: point d'entrée (commande Ga-ia ou panneau)

Généré depuis le ToolRegistry live (133 outils, 14 catégories).
Note : catalogue métier outils→apps (non branché UI). UI = apps.registry AppSpec.
"""

from typing import Optional


# ── Définition des 20 applications (regroupement outils -> apps) ──────────
# Chaque app référence des outils existants dans le ToolRegistry.
APPS = [
    {
        "id": "scanner_intrus",
        "nom": "Scanner Intrus",
        "icone": "🛡️",
        "famille": "Sécurité & Réseau",
        "description": "Détecte les appareils inconnus sur le LAN (RJ45 10.0.0.x) "
                       "et alerte en cas d'intrusion. Identifie, marque les connus, notifie.",
        "outils": ["intrusions", "identify_device", "mark_known", "connected_devices", "notify", "intrusion_event"],
        "entry": "!<intrusions>",
    },
    {
        "id": "gardien_wifi",
        "nom": "Gardien Wi-Fi",
        "icone": "📶",
        "famille": "Sécurité & Réseau",
        "description": "Connexion/déconnexion auto et monitoring du lien RJ45/Wi-Fi "
                       "entre les nœuds du cluster.",
        "outils": ["wifi_connect", "connected_devices", "load_nodes"],
        "entry": "réseau",
    },
    {
        "id": "maillage_cluster",
        "nom": "Maillage Cluster",
        "icone": "🕸️",
        "famille": "Sécurité & Réseau",
        "description": "Supervise les 3 nœuds (VM 10.0.0.10, Mini-PC 10.0.0.2, PC 10.0.0.1) "
                       "et répartit les tâches selon leurs capacités.",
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
        "description": "Prompt texte -> code CadQuery (sandbox) -> STL imprimable (D:\\Gaia\\models).",
        "outils": ["generate", "Path", "CircadianConfig"],
        "entry": "3d",
    },
]


# ── Index par famille ────────────────────────────────────────────────────
FAMILLES = {}
for _app in APPS:
    FAMILLES.setdefault(_app["famille"], []).append(_app["id"])


def get_apps(famille: Optional[str] = None) -> list:
    """Retourne les apps (toutes ou filtrées par famille)."""
    if famille:
        return [a for a in APPS if a["famille"] == famille]
    return list(APPS)


def get_app(app_id: str) -> Optional[dict]:
    for a in APPS:
        if a["id"] == app_id:
            return a
    return None


def familles() -> dict:
    return dict(FAMILLES)


def count() -> int:
    return len(APPS)


def outils_par_app(app_id: str) -> list:
    """Retourne les outils réellement présents dans le ToolRegistry pour cette app."""
    app = get_app(app_id)
    if not app:
        return []
    try:
        from kernel.tool import get_tool_registry
        r = get_tool_registry()
        noms = {t.get("name") for t in r.find()}
        return [o for o in app["outils"] if o in noms]
    except Exception:
        return app["outils"]


def apps_disponibles() -> list:
    """Apps dont au moins 1 outil est réellement enregistré."""
    try:
        from kernel.tool import get_tool_registry
        r = get_tool_registry()
        noms = {t.get("name") for t in r.find()}
        return [a for a in APPS if any(o in noms for o in a["outils"])]
    except Exception:
        return APPS


if __name__ == "__main__":
    print(f"{count()} applications / {len(FAMILLES)} familles")
    for fam, ids in FAMILLES.items():
        print(f"  [{fam}] {len(ids)} apps")
