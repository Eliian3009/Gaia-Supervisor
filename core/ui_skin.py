"""5 thèmes d'accent — sélection et persistance (chrome homogène)."""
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
