"""creations_bus.py — Bus global d'evenements « création » (images, preuves, médias).

Permet à n'importe quel module (image_gen, gaia_dreams_image, studio3d, ...)
d'annoncer une création à l'UI sans import cyclique :
    from core.creations_bus import emit_creation
    emit_creation(str(path), kind="image")

L'UI (ui.live_creations.LiveCreations) s'abonne via creations_bus.signal().
"""
from __future__ import annotations

from PyQt6.QtCore import QObject, pyqtSignal


class _CreationsBus(QObject):
    # path: str (chemin fichier), kind: str ("image"|"proof"|"3d"|"audio"|"text")
    creation_added = pyqtSignal(str, str)

    def emit_creation(self, path: str, kind: str = "image") -> None:
        self.creation_added.emit(str(path), kind)


# Instance unique (QObject doit vivre dans le thread UI ; creee paresseusement)
_bus: _CreationsBus | None = None


def signal() -> _CreationsBus:
    """Retourne l'instance unique du bus (créée au 1er appel, côté thread UI)."""
    global _bus
    if _bus is None:
        _bus = _CreationsBus()
    return _bus


def emit_creation(path: str, kind: str = "image") -> None:
    """Annonce une création à l'UI (no-op si le bus n'est pas encore monté)."""
    try:
        signal().emit_creation(path, kind)
    except Exception:
        # jamais bloquant : un émetteur hors thread UI ou avant l'UI ne doit pas crasher
        pass
