"""Contenu tutoriel fonctionnement — modules, ambiances, étapes."""
from __future__ import annotations

from dataclasses import dataclass

from apps.registry import EXPERT_NAV_GROUPS, get_app


@dataclass(frozen=True)
class ModuleTuto:
    app_id: str
    title: str
    icon: str
    group: str
    summary: str
    steps: tuple[str, ...]
    phrases: tuple[str, ...]
    limits: tuple[str, ...]
    screen: str  # relatif à docs/tuto/


def _group_for(app_id: str) -> str:
    for title, ids in EXPERT_NAV_GROUPS:
        if app_id in ids:
            return title
    return "🧊 Accueil"


# Screens validation : ../validation/screenshots/{id}.png
# Screens tuto : screenshots/0N-....png
_MODULE_DATA: dict[str, dict] = {
    "cube": {
        "summary": "Votre salon numérique — chat Ga-ia sans liste d'apps intimidante.",
        "steps": (
            "Lancez Lancer-GaiaOpal-Mode-Simple.bat.",
            "Lisez le message de bienvenue et les suggestions cliquables.",
            "Choisissez une ambiance sous l'en-tête — les idées changent.",
            "Utilisez caméra/micro à droite sans passer en expert.",
        ),
        "phrases": ("Que peux-tu faire pour moi ?", "Crée une image d'un coucher de soleil", "Montre ma caméra"),
        "limits": ("Pas de sidebar 21 modules — passez en expert si besoin.", "Python 3.11 + PyQt6 requis."),
        "screen": "screenshots/01-fenetre-mode-simple.png",
    },
    "chat": {
        "summary": "Parlez à Ga-ia en français — elle route vers le bon module.",
        "steps": (
            "Tapez dans le champ en bas ou cliquez une suggestion.",
            "Lisez Réflexion (gris) puis Ga-ia (vert).",
            "Mode expert : module Chat avec sélecteur de modèle Ollama.",
        ),
        "phrases": ("Résume mon agenda", "Scanne le Wi-Fi", "Génère une image d'un dragon"),
        "limits": ("Pas d'envoi mail/Wi-Fi direct depuis le chat (Trust=0).", "Qualité = modèle Ollama installé."),
        "screen": "../validation/screenshots/chat.png",
    },
    "agenda": {
        "summary": "Agenda familial — tâches, rappels, overview du jour.",
        "steps": (
            "Mode expert → 📅 Quotidien → Agenda.",
            "Saisissez texte + heure → Ajouter.",
            "Overview pour un résumé IA de la journée.",
            "Vue Brut pour export JSON.",
        ),
        "phrases": ("Montre mon agenda", "Qu'ai-je prévu aujourd'hui ?", "Ajoute rendez-vous dentiste 14h"),
        "limits": ("Pas de sync Google/Outlook en v1.2.", "Suppression sans undo."),
        "screen": "screenshots/06-mode-expert-agenda.png",
    },
    "mail": {
        "summary": "Courriel sécurisé — brouillon puis validation parentale.",
        "steps": (
            "Onglet Brouillon : destinataire, objet, corps.",
            "Créer brouillon → Confirmer l'envoi (dialogue obligatoire).",
            "OAuth Microsoft (QR) dans l'onglet Configuration si M365.",
        ),
        "phrases": ("Rédige un mail à maman pour les vacances", "Liste mes messages"),
        "limits": ("Envoi impossible sans confirmation.", "SMTP/Graph à configurer."),
        "screen": "../validation/screenshots/mail.png",
    },
    "network": {
        "summary": "Wi-Fi et Bluetooth — scanner, connecter, statut.",
        "steps": (
            "Onglet Wi-Fi : Scanner → sélectionner SSID → Connecter.",
            "Mot de passe + confirmation si demandé.",
            "Onglet Bluetooth : scan, appairage, sync.",
        ),
        "phrases": ("Scanne le Wi-Fi", "Connecte-moi au réseau Maison"),
        "limits": ("Chaque connexion = confirmation.", "Forcer = dialogue supplémentaire."),
        "screen": "screenshots/05-mode-expert-reseau.png",
    },
    "files": {
        "summary": "Vos documents — recherche RAG intelligente en français.",
        "steps": (
            "Indexer docs une première fois.",
            "Query : posez une question (« budget vacances »).",
            "OCR HF optionnel si hf_spaces_enabled.",
        ),
        "phrases": ("Cherche dans mes documents budget", "Indexe mes fichiers"),
        "limits": ("OCR cloud = opt-in.", "Re-indexer si dossiers déplacés."),
        "screen": "../validation/screenshots/files.png",
    },
    "dreams": {
        "summary": "Rêves et illustrations — créativité familiale.",
        "steps": (
            "Rêver → cycle onirique texte.",
            "Illustrer → PNG local (SD-Turbo si GPU).",
            "Image HF = opt-in cloud.",
        ),
        "phrases": ("Génère un rêve sur la mer", "Illustre le dernier rêve"),
        "limits": ("GPU recommandé.", "Image HF = opt-in."),
        "screen": "../validation/screenshots/dreams.png",
    },
    "studio3d": {
        "summary": "Impression 3D — prompt → fichier STL local.",
        "steps": (
            "Décrivez l'objet dans Prompt.",
            "Générer STL → fichier dans models/.",
            "Mesh HF pour meshes complexes (opt-in).",
        ),
        "phrases": ("Objet 3D : une étagère", "Génère un STL d'une tasse"),
        "limits": ("Qualité = prompt + CadQuery.", "Pas de CAO assemblages avancée."),
        "screen": "../validation/screenshots/studio3d.png",
    },
    "voice": {
        "summary": "Ga-ia vous parle — TTS local et liste micros.",
        "steps": (
            "Saisissez un texte → Speak.",
            "Lister périphériques audio.",
            "STT HF = opt-in cloud.",
        ),
        "phrases": ("Dis bonjour Gaia", "Parle-moi avec la synthèse vocale"),
        "limits": ("STT cloud = opt-in.", "Pas de téléphonie."),
        "screen": "../validation/screenshots/voice.png",
    },
    "vision": {
        "summary": "Caméras USB — aperçu live et présence.",
        "steps": (
            "Rafraîchir liste caméras.",
            "Aperçu live (mode simple : panneau média).",
            "Scène HF = description cloud opt-in.",
        ),
        "phrases": ("Active la caméra", "Liste les caméras USB"),
        "limits": ("Pas d'enregistrement cloud par défaut.", "Scène HF = opt-in."),
        "screen": "../validation/screenshots/vision.png",
    },
    "home": {
        "summary": "Domotique — lumières et prises du foyer.",
        "steps": (
            "Lister appareils (Home Assistant configuré).",
            "Sélectionner → Toggle on/off explicite.",
        ),
        "phrases": ("Liste domotique", "Allume la lumière du salon"),
        "limits": ("Chaque toggle = clic.", "domotic.py requis."),
        "screen": "../validation/screenshots/home.png",
    },
    "sense": {
        "summary": "Présence pièce via Wi-Fi CSI (ESP32 RuView).",
        "steps": (
            "Onboard docker-demo si premier usage.",
            "Présence (réel) avec nom de pièce.",
            "Claim check pour lint texte.",
        ),
        "phrases": ("Présence salon ?", "Y a-t-il quelqu'un dans la chambre ?"),
        "limits": ("ESP32 requis pour le réel.", "Lecture seule — pas de commande domo."),
        "screen": "../validation/screenshots/sense.png",
    },
    "world": {
        "summary": "Actualités — brief monde/tech/énergie en français.",
        "steps": (
            "Choisir catégorie → Brief.",
            "Cache pour mode offline.",
        ),
        "phrases": ("Brief monde", "Actualités tech"),
        "limits": ("Lecture seule.", "Réseau pour refresh hors cache."),
        "screen": "../validation/screenshots/world.png",
    },
    "autopilot": {
        "summary": "Mode autonome — file d'objectifs avec prudence.",
        "steps": (
            "Mode simple : cocher Mode autonome en haut.",
            "Ou module Autopilot : ON → saisir objectif → Enqueue.",
            "Kill-switch pour arrêt d'urgence.",
        ),
        "phrases": ("Active le mode autonome", "Génère une image puis enregistre-la"),
        "limits": ("OFF par défaut.", "ON = Trust=1 — supervision recommandée."),
        "screen": "screenshots/03-mode-simple-autopilot.png",
    },
    "skills": {
        "summary": "Compétences Ga-ia — catalogue SKILL.md local.",
        "steps": (
            "Rechercher par mot-clé.",
            "Lire le corps SKILL.md.",
            "Le chat injecte les skills matchées.",
        ),
        "phrases": ("Liste les skills", "Trouve une skill créative"),
        "limits": ("Hub = consultation seule.", "Exécution via chat."),
        "screen": "../validation/screenshots/skills.png",
    },
    "fleet": {
        "summary": "Flotte d'agents — objectifs parallèles (avancé).",
        "steps": (
            "Saisir un objectif par ligne.",
            "Enqueue fleet → activer Autopilot.",
        ),
        "phrases": ("Lance une flotte d'agents"),
        "limits": ("orca_spawn = Autopilot ON.", "Forte conso CPU/RAM."),
        "screen": "../validation/screenshots/fleet.png",
    },
    "deploy": {
        "summary": "Déploiement Openship — SSH/rsync (IT).",
        "steps": (
            "List / Status pour lecture.",
            "Enqueue deploy → Autopilot ON pour exécution.",
        ),
        "phrases": ("Statut deploy", "Enqueue deploy gaia-opal"),
        "limits": ("Deploy réel = Autopilot + SSH.", "Try deploy UI bloqué."),
        "screen": "../validation/screenshots/deploy.png",
    },
    "terminal": {
        "summary": "Terminal outils — appel direct ToolRegistry.",
        "steps": (
            "Nom outil + args JSON.",
            "Réponse ok/err structurée.",
        ),
        "phrases": ("!agenda_list", "!wifi_status"),
        "limits": ("Outils mutatifs bloqués.", "Non adapté aux enfants."),
        "screen": "../validation/screenshots/terminal.png",
    },
    "codegraph": {
        "summary": "Graphe de code — impact avant merge.",
        "steps": (
            "Build graphe du repo.",
            "Impact radius sur fichiers modifiés.",
        ),
        "phrases": ("Impact de agent_loop.py"),
        "limits": ("Analyse locale — ne modifie pas le code.", "Orienté développeurs."),
        "screen": "../validation/screenshots/codegraph.png",
    },
    "health": {
        "summary": "Santé du PC — CPU, RAM, disque, cluster.",
        "steps": (
            "Diagnose pour snapshot instantané.",
            "Telemetry pour nœuds cluster.",
        ),
        "phrases": ("Diagnostique mon PC", "Santé du cluster"),
        "limits": ("Lecture seule.", "Ne répare pas automatiquement."),
        "screen": "../validation/screenshots/health.png",
    },
    "github": {
        "summary": "GitHub — recherche repos open source.",
        "steps": (
            "search_repos avec mot-clé.",
            "repo_info avec owner/repo.",
        ),
        "phrases": ("Cherche des repos RAG local", "Info repo ollama/ollama"),
        "limits": ("Lecture API publique.", "Pas de clone/push depuis l'app."),
        "screen": "../validation/screenshots/github.png",
    },
}


def build_modules() -> list[ModuleTuto]:
    order = [
        "cube", "chat", "agenda", "mail", "network", "files",
        "dreams", "studio3d", "voice", "vision", "home", "sense", "world",
        "autopilot", "skills", "fleet", "deploy",
        "terminal", "codegraph", "health", "github",
    ]
    out: list[ModuleTuto] = []
    for app_id in order:
        app = get_app(app_id)
        if not app:
            continue
        d = _MODULE_DATA.get(app_id, {})
        out.append(
            ModuleTuto(
                app_id=app_id,
                title=app.title,
                icon=app.icon,
                group=_group_for(app_id),
                summary=d.get("summary", app.description),
                steps=d.get("steps", ()),
                phrases=d.get("phrases", ()),
                limits=d.get("limits", ()),
                screen=d.get("screen", f"../validation/screenshots/{app_id}.png"),
            )
        )
    return out


AMBIANCES = [
    ("✨ Découverte", "Tout ce que Ga-ia sait faire", "cube, chat"),
    ("🎙️ Voix & images", "Parler et créer des visuels", "chat, voice, dreams"),
    ("🖼️ Photos & style", "Illustrations soignées", "dreams, studio3d, vision"),
    ("📷 Images HD", "Qualité visuelle", "dreams, vision, chat"),
    ("🎬 Vidéo & mouvement", "Caméra live", "vision, voice, dreams"),
    ("📞 Appels & mémoire", "Voix + continuité", "voice, chat, agenda"),
    ("🔒 Mémoire privée", "RAG local", "files, chat, agenda"),
    ("🎭 Scénarios & rôles", "Histoires et skills", "dreams, chat, skills"),
    ("💬 Chat libre", "Modèle Ollama local", "chat"),
    ("⚡ Session rapide", "Questions express", "chat, agenda"),
    ("👥 Personnages", "Bibliothèque skills", "skills, dreams, chat"),
]
