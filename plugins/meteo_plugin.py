"""Plugin exemple V140 — météo / horloge (hors core, Trust=0, fs_read)."""


def meteo_tool(ville: str = "") -> str:
    return f"meteo {ville}: 18C"


def horloge_tool() -> str:
    from datetime import datetime

    return datetime.now().isoformat()


def _interne() -> str:
    return "pas un outil"
