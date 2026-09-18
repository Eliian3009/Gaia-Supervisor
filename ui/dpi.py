"""Aide HiDPI / Responsive — echelles et bornes fluides (Volume 38).

PyQt6 est nativement HiDPI : toutes les tailles de widgets sont exprimees en
pixels logiques (DIP) et suivent automatiquement l'echelle Windows
(100/125/150/200 %). Ce module ajoute les briques « fluides » demandees par le
Volume 38 (rendu net sur tous les ecrans) :

- ``dpi_scale()``    : facteur d'echelle logique (1.0 = 96 dpi), sans exiger
                       de QApplication (retourne 1.0 si aucune n'existe).
- ``fluid_bounds()`` : bornes [min, max] proportionnelles pour remplacer les
                       ``setFixedWidth`` en pixels durs par des plages que le
                       QSplitter ajuste (splitters proportionnels, stretch
                       factors conserves).

Aucun chemin / port / IP en dur ; aucun etat global.
"""
from __future__ import annotations

_DPI_SCALE_CACHE: float | None = None


def dpi_scale() -> float:
    """Facteur d'echelle DPI logique de l'ecran primaire (1.0 = 96 dpi).

    Ne cree jamais de QApplication : si aucune n'existe, retourne 1.0.
    Borne a [0.9, 2.0] pour eviter les valeurs aberrantes (multi-ecrans,
    RDP, machines sans ecran — Trust=0 : jamais de lever d'exception).
    Cache process-local : le DPI ne change pas pendant une session UI.
    """
    global _DPI_SCALE_CACHE
    if _DPI_SCALE_CACHE is not None:
        return _DPI_SCALE_CACHE
    try:
        from PyQt6.QtGui import QGuiApplication

        app = QGuiApplication.instance()
        if app is None:
            return 1.0
        screen = app.primaryScreen()
        if screen is None:
            return 1.0
        dpi = float(screen.logicalDotsPerInch())
        if dpi <= 0:
            return 1.0
        _DPI_SCALE_CACHE = max(0.9, min(2.0, dpi / 96.0))
        return _DPI_SCALE_CACHE
    except Exception:
        return 1.0


def invalidate_dpi_scale() -> None:
    """Force la relecture DPI au prochain appel."""
    global _DPI_SCALE_CACHE
    _DPI_SCALE_CACHE = None


def fluid_bounds(
    base: int,
    *,
    min_frac: float = 0.8,
    max_frac: float = 1.4,
) -> tuple[int, int]:
    """Bornes de largeur fluides pour un panneau chrome de largeur ``base``.

    Retourne ``(min_w, max_w)`` : le panneau reste proportionnel — le QSplitter
    peut le redimensionner entre ``base * min_frac`` et
    ``base * max(1.0, dpi_scale()) * max_frac`` (marge supplementaire quand les
    polices grossissent a 125/150 %). Remplace les ``setFixedWidth`` en dur :
    a l'etirement, les stretch factors du splitter repartissent l'espace.
    """
    low = int(round(base * min_frac))
    hi = int(round(base * max(1.0, dpi_scale()) * max_frac))
    return max(1, low), max(low, hi)
