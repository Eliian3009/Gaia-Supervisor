"""modules/mic_manager.py — Gestionnaire de microphones pour Gaia-Opal."""
from __future__ import annotations
import logging

logger = logging.getLogger(__name__)


class MicDevice:
    def __init__(self, index: int, name: str, channels: int = 2, samplerate: int = 44100, is_default: bool = False):
        self.index = index
        self.name = name
        self.channels = channels
        self.samplerate = samplerate
        self.is_default = is_default


class MicManager:
    """Stub micro — retourne une liste par défaut (pas de sounddevice)."""

    _meter_active = False

    def list_mics(self) -> list[MicDevice]:
        """Retourne la liste des micros (stub)."""
        return [
            MicDevice(index=0, name="Micro par défaut", channels=1, samplerate=44100, is_default=True),
        ]

    def start_meter(self, index: int) -> bool:
        """Démarre le monitoring du niveau (stub)."""
        self._meter_active = True
        return True

    def stop_meter(self) -> None:
        """Arrête le monitoring (stub)."""
        self._meter_active = False

    def get_level(self) -> float:
        """Retourne le niveau actuel (stub)."""
        return 0.0


# Instance globale
mic_manager = MicManager()
