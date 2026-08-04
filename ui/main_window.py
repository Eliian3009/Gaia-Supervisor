"""DÉPRÉCIÉ v1.1 — archivé dans legacy/archived/main_window_full.py

Entry actif : gaia_opal.GaiaOpalWindow (21 apps).
"""
from __future__ import annotations

import warnings

warnings.warn(
    "ui.main_window supprimé en v1.1 — utilisez gaia_opal.py",
    DeprecationWarning,
    stacklevel=2,
)


class GaiaOpalWindow:  # pragma: no cover - stub compat imports
    """Stub — ne pas instancier."""

    def __init__(self, *args, **kwargs):
        raise RuntimeError(
            "ui.main_window est déprécié v1.1 — lancez Lancer-GaiaOpal.bat"
        )
