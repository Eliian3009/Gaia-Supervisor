"""Application des 5 layouts d'interface sur le shell expert."""
from __future__ import annotations

from core.ui_skin import get_concept
from ui.insight_mount import apply_insight_skin, ensure_insight_visible
from ui.pill_metrics import SKIN_ROW_HEIGHTS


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
    insight_rail = getattr(shell, "insight_rail", None)

    mod_h, rail_h = SKIN_ROW_HEIGHTS.get(slug, (42, 42))
    show_modules = slug in ("rail-contextuel", "onglets-recherche", "flux-unique")

    if module_bar is not None:
        module_bar.setVisible(show_modules)
        module_bar.setFixedHeight(mod_h)

    if agent_rail is not None:
        agent_rail.setFixedHeight(rail_h)

    if header is not None and hasattr(header, "agent_combo"):
        header.agent_combo.setVisible(slug != "chat-first" and not getattr(header, "_expert", False))

    ensure_insight_visible(insight_rail)
    apply_insight_skin(insight_rail, accent)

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
