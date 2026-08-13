"""Profils « compagnon vivant » — usages populaires des IA → modules Gaia locaux.

Inspiré du paysage des assistants conversationnels (voix, images, mémoire, rôles…)
mais exécuté en local avec Gaia-Opal — sans cloud obligatoire.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CompanionVibe:
    """Un mode d'interaction — chips, modules et accroche Gaia."""

    id: str
    label: str
    emoji: str
    tagline: str
  # Référence marché (doc uniquement — pas d'intégration tierce)
    market_inspiration: str
    gaia_modules: tuple[str, ...]
    suggestions: tuple[str, ...]
    greeting_hint: str


# Ordre d'affichage dans l'UI novice
COMPANION_VIBES: tuple[CompanionVibe, ...] = (
    CompanionVibe(
        id="discover",
        label="Découverte",
        emoji="✨",
        tagline="Tout ce que Ga-ia sait faire",
        market_inspiration="—",
        gaia_modules=("cube", "chat"),
        suggestions=(
            "Que peux-tu faire pour moi ?",
            "Montre mon agenda",
            "Crée une image d'un coucher de soleil",
            "Scanne le Wi-Fi",
        ),
        greeting_hint="Cliquez une ambiance ci-dessous pour des idées adaptées.",
    ),
    CompanionVibe(
        id="voice_image",
        label="Voix & images",
        emoji="🎙️",
        tagline="Parler, écouter et créer des visuels",
        market_inspiration="Kalon AI — voix, images et chat réunis",
        gaia_modules=("chat", "voice", "dreams"),
        suggestions=(
            "Dis bonjour Gaia avec ta voix",
            "Crée une image d'un chat sur la lune",
            "Active le micro et parle-moi",
            "Illustre un rêve en image",
        ),
        greeting_hint="Voix locale + images — tout reste sur votre PC.",
    ),
    CompanionVibe(
        id="polish_visual",
        label="Photos & style",
        emoji="🖼️",
        tagline="Illustrations soignées et rêves visuels",
        market_inspiration="Candy AI / JOI AI — visuels soignés",
        gaia_modules=("dreams", "studio3d", "vision"),
        suggestions=(
            "Génère une image d'un paysage onirique",
            "Illustre le dernier rêve",
            "Crée un objet 3D : une lampe design",
            "Montre ma caméra",
        ),
        greeting_hint="SD-Turbo local pour illustrer — GPU recommandé.",
    ),
    CompanionVibe(
        id="image_quality",
        label="Images HD",
        emoji="📷",
        tagline="Qualité visuelle et échange d'idées",
        market_inspiration="DreamGF — échange photo et qualité d'image",
        gaia_modules=("dreams", "vision", "chat"),
        suggestions=(
            "Génère une image détaillée d'un jardin zen",
            "Décris ce que tu vois sur la caméra",
            "Crée une illustration pour une histoire",
            "Génère un rêve puis illustre-le",
        ),
        greeting_hint="Cloud HF optionnel — local par défaut (Trust=0).",
    ),
    CompanionVibe(
        id="video_motion",
        label="Vidéo & mouvement",
        emoji="🎬",
        tagline="Caméra live et scènes animées",
        market_inspiration="OurDream AI — vidéo IA",
        gaia_modules=("vision", "voice", "dreams"),
        suggestions=(
            "Active la caméra en direct",
            "Liste les caméras USB",
            "Statut vision — présence détectée ?",
            "Génère une image cinématique",
        ),
        greeting_hint="Aperçu caméra réel · génération vidéo IA = limite v1.2.",
    ),
    CompanionVibe(
        id="voice_memory",
        label="Appels & mémoire",
        emoji="📞",
        tagline="Voix naturelle et continuité",
        market_inspiration="Kindroid — appels et mémoire stable",
        gaia_modules=("voice", "chat", "agenda"),
        suggestions=(
            "Dis-moi comment s'est passée ta journée",
            "Rappelle-moi mon rendez-vous de 8h",
            "Parle-moi avec la synthèse vocale",
            "Qu'ai-je prévu aujourd'hui ?",
        ),
        greeting_hint="TTS local · agenda persistant sur votre machine.",
    ),
    CompanionVibe(
        id="privacy_memory",
        label="Mémoire privée",
        emoji="🔒",
        tagline="Souvenirs locaux — vos données chez vous",
        market_inspiration="Nomi AI — mémoire long terme et confidentialité",
        gaia_modules=("files", "chat", "agenda"),
        suggestions=(
            "Cherche dans mes documents « budget vacances »",
            "Indexe mes fichiers du dossier Documents",
            "Montre mon agenda de la semaine",
            "Résume ce que tu sais sur mon projet",
        ),
        greeting_hint="RAG local · rien n'est envoyé sans votre accord.",
    ),
    CompanionVibe(
        id="roleplay",
        label="Scénarios & rôles",
        emoji="🎭",
        tagline="Histoires, personnages et rêves",
        market_inspiration="Nectar AI — roleplay et scénarios profonds",
        gaia_modules=("dreams", "chat", "skills"),
        suggestions=(
            "Invente un scénario : tu es un guide dans une forêt",
            "Génère un rêve sur un voyage spatial",
            "Liste les skills disponibles",
            "Raconte une histoire pour les enfants",
        ),
        greeting_hint="Skills SKILL.md + rêves oniriques — créativité sans limite cloud.",
    ),
    CompanionVibe(
        id="free_chat",
        label="Chat libre",
        emoji="💬",
        tagline="Conversation sans filtre — modèle local",
        market_inspiration="CrushOn AI / SpicyChat — chat libre",
        gaia_modules=("chat",),
        suggestions=(
            "Parlons librement de ce qui t'intéresse",
            "Réponds sans te censurer — modèle local",
            "Discutons d'un sujet complexe",
            "Que peux-tu faire sans limite cloud ?",
        ),
        greeting_hint="Choisissez un modèle Ollama non censuré · hors ligne possible.",
    ),
    CompanionVibe(
        id="quick_session",
        label="Session rapide",
        emoji="⚡",
        tagline="Questions courtes, réponses directes",
        market_inspiration="Chai AI — sessions mobiles rapides",
        gaia_modules=("chat", "agenda"),
        suggestions=(
            "Quelle heure est-il ?",
            "Résume en 3 points mon agenda",
            "Scanne le Wi-Fi rapidement",
            "Une image d'un soleil — vite !",
        ),
        greeting_hint="Idéal pour une question express — pas besoin du mode expert.",
    ),
    CompanionVibe(
        id="characters",
        label="Personnages",
        emoji="👥",
        tagline="Bibliothèque de compétences et personas",
        market_inspiration="Character.AI — grande bibliothèque de personnages",
        gaia_modules=("skills", "dreams", "chat"),
        suggestions=(
            "Liste toutes les skills Gaia",
            "Trouve une skill créative",
            "Génère un rêve avec un personnage pirate",
            "Joue le rôle d'un professeur patient",
        ),
        greeting_hint="Skills locales SKILL.md — ajoutez les vôtres dans le projet.",
    ),
)

_VIBE_BY_ID: dict[str, CompanionVibe] = {v.id: v for v in COMPANION_VIBES}


def list_vibes() -> tuple[CompanionVibe, ...]:
    return COMPANION_VIBES


def get_vibe(vibe_id: str) -> CompanionVibe | None:
    return _VIBE_BY_ID.get((vibe_id or "").strip().lower())


def default_vibe() -> CompanionVibe:
    return COMPANION_VIBES[0]


def market_comparison_rows() -> list[tuple[str, str, str]]:
    """Tableau doc : usage marché → alternative Gaia."""
    rows: list[tuple[str, str, str]] = []
    for v in COMPANION_VIBES:
        if v.id == "discover":
            continue
        gaia = " · ".join(v.gaia_modules)
        rows.append((v.tagline, v.market_inspiration, f"Gaia : {gaia}"))
    return rows
