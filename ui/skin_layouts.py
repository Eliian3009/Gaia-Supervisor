"""Application des 5 layouts d'interface sur le shell expert."""
from __future__ import annotations

from core.ui_skin import get_concept


def apply_skin_layout(shell, slug: str) -> None:
    """Ajuste visibilité et styles du shell selon le concept UI."""
    variant = get_concept(slug)
    if variant is None:
        return

    accent = variant.accent
    module_bar = getattr(shell, "module_bar", None)
    agent_rail = getattr(shell, "agent_rail", None)
    stage = getattr(shell, "_stage_host", None)
    header = getattr(shell, "header", None)

    show_modules = slug in ("rail-contextuel", "onglets-recherche", "flux-unique")
    if module_bar is not None:
        module_bar.setVisible(show_modules)
        if slug == "onglets-recherche":
            module_bar.setFixedHeight(40)
        elif slug == "flux-unique":
            module_bar.setFixedHeight(32)
        else:
            module_bar.setFixedHeight(36)

    if agent_rail is not None:
        if slug == "hub-tuiles":
            agent_rail.setFixedHeight(40)
        elif slug == "chat-first":
            agent_rail.setFixedHeight(38)
        else:
            agent_rail.setFixedHeight(38)

    if header is not None and hasattr(header, "agent_combo"):
        header.agent_combo.setVisible(slug != "chat-first" and not getattr(header, "_expert", False))

    if stage is not None:
        stage.setStyleSheet(
            f"""
            QWidget#expert_stage_host {{
                border-left: 2px solid {accent};
            }}
            """
        )

    if hasattr(shell, "skin_selector"):
        shell.skin_selector.setToolTip(f"{variant.title} — {variant.tagline}")
