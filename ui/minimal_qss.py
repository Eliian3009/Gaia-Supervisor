"""QSS partagé — interface minimaliste Gaia-Opal v2."""
from ui.minimal_qss_shell import minimal_shell_qss
from ui.minimal_qss_global import minimal_global_qss


def insight_rail_qss(t: dict) -> str:
    """QSS pour l'insight rail — style minimaliste verre dépoli."""
    panel = t.get("panel", "#18181b")
    line = t.get("line", "#131315")
    ink = t.get("ink", "#fafafa")
    muted = t.get("muted", "#a1a1aa")
    return f"""
    QFrame#insightRail {{
        background: {panel};
        border-left: 1px solid {line};
    }}
    QLabel#railTitle {{
        color: {ink};
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.8px;
        text-transform: uppercase;
    }}
    QLabel#railLabel {{
        color: {muted};
        font-size: 10px;
    }}
    """


__all__ = ["minimal_shell_qss", "minimal_global_qss", "insight_rail_qss"]
