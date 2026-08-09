"""core/creations_bus.py — Pont Qt vers le bus canonique des créations.

Le bus canonique (thread-safe, SANS Qt) vit dans modules.creations_bus.
Ce module en est l'adaptateur UI : il s'abonne au bus canonique et ré-émet
un pyqtSignal `creation_added(path, kind)` vers l'UI (ui.live_creations).

Rétro-compatibilité : emit_creation(path, kind) reste l'API utilisée par
image_gen / gaia_3d / gaia_dreams_image ; elle délègue désormais au bus
canonique (qui notifie l'UI via ce pont). Aucun appelant n'est cassé.
"""
from __future__ import annotations

from PyQt6.QtCore import QObject, pyqtSignal

# Bus canonique (thread-safe, sans Qt). Import volontairement ici : ce module
# est chargé côté UI, PyQt6 est disponible. Pas de cycle (modules.creations_bus
# n'importe rien de lourd).
from modules.creations_bus import bus as _canonical_bus


class _CreationsBus(QObject):
    # path: str (chemin fichier), kind: str ("image"|"proof"|"3d"|"audio"|"text")
    creation_added = pyqtSignal(str, str)

    def emit_creation(self, path: str, kind: str = "image") -> None:
        self.creation_added.emit(str(path), kind)


# Instance unique (QObject doit vivre dans le thread UI ; crée paresseusement)
_bus: _CreationsBus | None = None


def signal() -> _CreationsBus:
    """Retourne l'instance unique du bus (créée au 1er appel, côté thread UI)."""
    global _bus
    if _bus is None:
        _bus = _CreationsBus()
    return _bus


def _relay(item: dict) -> None:
    """Ré-émet une création du bus canonique vers le signal Qt de l'UI."""
    try:
        path = item.get("path", "")
        kind = item.get("kind", "image")
        signal().emit_creation(str(path), str(kind))
    except Exception:
        # jamais bloquant : un émetteur hors thread UI ou avant l'UI ne doit pas crasher
        pass


# Abonnement unique et idempotent au bus canonique (notifie l'UI en direct)
_canonical_bus.subscribe(_relay)


def emit_creation(path: str, kind: str = "image") -> None:
    """Annonce une création : publie sur le bus canonique (qui notifie l'UI)."""
    try:
        _canonical_bus.publish({"path": str(path), "kind": kind})
    except Exception:
        pass
