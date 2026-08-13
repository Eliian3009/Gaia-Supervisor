"""Agent — Connexion (Wi-Fi, Bluetooth, USB)."""
from __future__ import annotations

from core.agents.types import SpecialistAgent

AGENT = SpecialistAgent(
    "connection",
    "Connexion",
    "📶",
    "Wi-Fi, Bluetooth, USB — connexion, analyse et appairage.",
    keywords=(
        "wifi", "wi-fi", "réseau", "reseau", "bluetooth", "bt ", "usb",
        "connecter", "déconnecter", "deconnecter", "scan", "appairer", "pair",
        "caméra", "camera", "temu", "périphérique",
    ),
    app_ids=("connection_hub",),
    system_hint=(
        "Tu es l'agent Connexion. Wi-Fi, Bluetooth et USB locaux — diagnostic, "
        "connexion et appairage automatisé (Trust=0 pour actions sensibles)."
    ),
)

APP_HINTS: tuple[tuple[tuple[str, ...], str], ...] = (
    (("wifi", "wi-fi", "réseau", "reseau"), "connection_hub"),
    (("bluetooth", "bt ", "appairer"), "connection_hub"),
    (("usb", "caméra", "camera", "temu"), "connection_hub"),
)
