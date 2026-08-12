#!/usr/bin/env python3
"""Skin UI unifiée — expose les 5 concepts comme variantes thématiques.

Ce module agit comme un *skin selector* pour Gaia-Opal UI :
- Charge les métadonnées des 5 concepts présentés
- Fournit une API pour switcher entre variants
- Intègre dans ui/themes.py + apps/ui_skin_selector.py

Usage:
    from skin_interface_unifiee import list_concepts, get_concept
    print(get_concept("rail-contextuel")["title"])
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

BASE_DIR = Path(__file__).resolve().parents[1]  # repo root

_CONCEPT_META = {
    "chat-first": {"accent": "#25d36e"},
    "hub-tuiles": {"accent": "#0078d7"},
    "rail-contextuel": {"accent": "#f09040"},
    "onglets-recherche": {"accent": "#674ea7"},
    "flux-unique": {"accent": "#008080"},
}


@dataclass(frozen=True)
class SkinVariant:
    slug: str
    title: str
    tagline: str
    best_for: str
    accent: str = "#f09040"
    modules_count: int = 401  # v100-v500
    theme: str = "wasteland-orange-rouille"
    version: str = "v5.0.0-opal"
    html_file: Optional[str] = None
    pdf_file: Optional[str] = None


def _pres_dir() -> Path:
    return BASE_DIR / "docs" / "presentation" / "alternatives-unifiees"


def list_concepts() -> list[SkinVariant]:
    """Listing des 5 concepts UI unifiée (variantes de skin)."""
    pres = _pres_dir()
    raw = {
        "chat-first": SkinVariant(
            slug="chat-first",
            title="Chat d'abord",
            tagline="Une fenêtre, une conversation — tout le reste en second plan",
            best_for="Famille, télétravail, usage quotidien conversationnel",
            accent=_CONCEPT_META["chat-first"]["accent"],
            html_file="concept-01-chat-first.html",
        ),
        "hub-tuiles": SkinVariant(
            slug="hub-tuiles",
            title="Hubs en tuiles",
            tagline="5 portes d'entrée — chaque zone déploie ses modules",
            best_for="Tablette, écran tactile, utilisateurs visuels",
            accent=_CONCEPT_META["hub-tuiles"]["accent"],
            html_file="concept-02-hub-tuiles.html",
        ),
        "rail-contextuel": SkinVariant(
            slug="rail-contextuel",
            title="Rail contextuel",
            tagline="5 icônes à gauche — contenu et raccourcis à droite",
            best_for="Desktop quotidien, utilisateurs intermédiaires",
            accent=_CONCEPT_META["rail-contextuel"]["accent"],
            html_file="concept-03-rail-contextuel.html",
        ),
        "onglets-recherche": SkinVariant(
            slug="onglets-recherche",
            title="Onglets + recherche",
            tagline="5 onglets en haut — palette universelle pour tout atteindre",
            best_for="Power users légers, développeurs occasionnels",
            accent=_CONCEPT_META["onglets-recherche"]["accent"],
            html_file="concept-04-onglets-recherche.html",
        ),
        "flux-unique": SkinVariant(
            slug="flux-unique",
            title="Flux unique",
            tagline="Un seul défilement — sections repliables par intention",
            best_for="Usage familial, premier contact, démo produit",
            accent=_CONCEPT_META["flux-unique"]["accent"],
            html_file="concept-05-flux-unique.html",
        ),
    }
    result = []
    for slug, v in raw.items():
        html_path = pres / v.html_file if v.html_file else None
        result.append(
            SkinVariant(
                slug=v.slug,
                title=v.title,
                tagline=v.tagline,
                best_for=v.best_for,
                accent=v.accent,
                modules_count=v.modules_count,
                theme=v.theme,
                version=v.version,
                html_file=v.html_file if html_path and html_path.exists() else None,
                pdf_file=v.pdf_file,
            )
        )
    return result


def get_concept(slug: str) -> Optional[SkinVariant]:
    """Retourne un concept par slug, ou None si introuvable."""
    for c in list_concepts():
        if c.slug == slug:
            return c
    return None


def get_recommended() -> SkinVariant:
    """Concept recommandé : hybridation Rail contextuel (3) + Chat d'abord (1) + ⌘K (4)."""
    return list_concepts()[2]  # rail-contextuel


def main() -> None:
    """Point d'entrée CLI : liste les concepts disponibles."""
    print("=== Skin Variants — Gaia-Opal UI Unifiée ===")
    print(f"Version : {list_concepts()[0].version}")
    print(f"Modules : {list_concepts()[0].modules_count} (v100-v500)")
    print(f"Theme : {list_concepts()[0].theme}\n")

    for i, c in enumerate(list_concepts(), 1):
        print(f"{i}. {c.title}")
        print(f"   Slug : {c.slug}")
        print(f"   Tagline : {c.tagline}")
        print(f"   Best for : {c.best_for}")
        if c.html_file:
            print(f"   HTML : docs/presentation/alternatives-unifiees/{c.html_file}")
        if c.pdf_file:
            print(f"   PDF  : docs/presentation/exports/{c.pdf_file.split('/')[-1]}")
        print()


if __name__ == "__main__":
    main()