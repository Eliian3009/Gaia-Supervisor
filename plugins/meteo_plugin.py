"""meteo_plugin.py — V140 : exemple de plugin tiers (écosystème open-source).

Un plugin externe = module Python posé dans <GAIA_BASE>/plugins (clé config
`plugins_dir`). Le core ne connaît RIEN de lui : `core/plugin_loader.py`
l'importe au boot et enregistre automatiquement ses fonctions `*_tool`
(whitelist stricte : seul ce suffixe est exposé au ToolRegistry).

Trust=0 : aucune écriture hors plugins_dir, aucun chemin en dur, un plugin
défaillant est marqué 'error' sans jamais casser le boot.

Pour tester manuellement :
    python core/plugin_loader.py            # état (discover + loaded)
    python -m pytest tests/test_v140_plugin_loader.py
"""


def meteo_tool(ville: str = "Paris") -> str:
    """Météo simulée (démonstration plugin — pas de réseau)."""
    base = {
        "Paris": "18°C, ciel dégagé",
        "Lyon": "20°C, averses",
        "Marseille": "25°C, soleil",
        "Toulouse": "22°C, vent faible",
    }
    return f"météo {ville}: {base.get(ville, 'données indisponibles')}"


def horloge_tool() -> str:
    """Heure locale formatée (plugin écosystème)."""
    import time

    return time.strftime("%H:%M:%S")


def _interne() -> str:
    """Exclu par la whitelist (pas de suffixe _tool)."""
    return "non exposé"
