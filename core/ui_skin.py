"""core/ui_skin.py — API unifiée de skin interface pour Gaia-Opal.

Wrapper autour de scripts/skin_interface_unifiee.py (concepts UI unifiés).
Expose les fonctions utilisées par gaia_opal.py et expert_shell.py.

DEFAULT_SKIN, SkinVariant, list_concepts, get_concept, get_recommended,
get_ui_skin, set_ui_skin — tous exposés pour compatibilité avec l'existant.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from core.gaia_common import cfg, set_cfg

DEFAULT_SKIN = "rail-contextuel"


@dataclass(frozen=True)
class SkinVariant:
    slug: str
    title: str
    tagline: str
    best_for: str
    accent: str
    icon: str = "○"


_SKINS: tuple[SkinVariant, ...] = (
    SkinVariant(
        "chat-first",
        "Chat d'abord",
        "Une fenêtre, une conversation — tout le reste en second plan",
        "Famille, télétravail, usage quotidien conversationnel",
        "#25d36e",
        "💬",
    ),
    SkinVariant(
        "hub-tuiles",
        "Hubs en tuiles",
        "5 portes d'entrée — chaque zone déploie ses modules",
        "Tablette, écran tactile, utilisateurs visuels",
        "#0078d7",
        "◼",
    ),
    SkinVariant(
        "rail-contextuel",
        "Rail contextuel",
        "5 icônes à gauche — contenu et raccourcis à droite",
        "Desktop quotidien, utilisateurs intermédiaires",
        "#f09040",
        "│",
    ),
    SkinVariant(
        "onglets-recherche",
        "Onglets + recherche",
        "5 onglets en haut — palette universelle pour tout atteindre",
        "Power users légers, développeurs occasionnels",
        "#674ea7",
        "⋯",
    ),
    SkinVariant(
        "flux-unique",
        "Flux unique",
        "Un seul défilement — sections repliables par intention",
        "Usage familial, premier contact, démo produit",
        "#008080",
        "↓",
    ),
)

_BY_SLUG = {s.slug: s for s in _SKINS}


def list_concepts() -> list[SkinVariant]:
    return list(_SKINS)


def get_concept(slug: str) -> Optional[SkinVariant]:
    return _BY_SLUG.get(slug)


def get_recommended() -> SkinVariant:
    return _BY_SLUG[DEFAULT_SKIN]


def get_ui_skin() -> str:
    slug = str(cfg("ui_skin", DEFAULT_SKIN) or DEFAULT_SKIN).strip()
    return slug if slug in _BY_SLUG else DEFAULT_SKIN


def set_ui_skin(slug: str) -> str:
    slug = str(slug or DEFAULT_SKIN).strip()
    if slug not in _BY_SLUG:
        slug = DEFAULT_SKIN
    set_cfg("ui_skin", slug)
    return slug


# ── Widget Phrien (barre latérale des concepts UI unifiés) ──────────────
# Import direct — le build_opal.spec a déjà skin_interface_unifiee dans hiddenimports
# et scripts/ dans les datas. Pas de manipulation sys.path nécessaire dans le bundle.
try:
    from scripts.skin_interface_unifiee import (
        get_concept as _get_concept,
        list_concepts as _list_concepts,
        SkinVariant as _SkinVariant,
        get_recommended as _get_recommended,
    )
    _HAS_SKIN_INTERFACE = True
except ImportError:
    _HAS_SKIN_INTERFACE = False
    _get_concept = None
    _list_concepts = None
    _SkinVariant = None
    _get_recommended = None


def get_concept_external(slug: str):
    """Retourne un concept depuis l'interface skin unifiée (bundle-safe)."""
    if not _HAS_SKIN_INTERFACE or _get_concept is None:
        return None
    try:
        return _get_concept(slug)
    except Exception:
        return None


def list_concepts_unified():
    """Liste tous les concepts UI unifiés depuis interface skin."""
    if not _HAS_SKIN_INTERFACE or _list_concepts is None:
        return []
    try:
        return _list_concepts()
    except Exception:
        return []


def get_recommended_unified():
    """Concept recommandé depuis interface skin unifiée."""
    if not _HAS_SKIN_INTERFACE or _get_recommended is None:
        return None
    try:
        return _get_recommended()
    except Exception:
        return None