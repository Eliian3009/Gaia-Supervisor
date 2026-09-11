"""Application des thèmes d'accent — chrome homogène rail-contextuel."""
from __future__ import annotations

from core.ui_skin import DEFAULT_SKIN, get_concept
from ui.amber_glass import theme_accent
from ui.insight_mount import apply_insight_skin, ensure_insight_visible
from ui.pill_metrics import SKIN_ROW_HEIGHTS

# Référence unique : structure et métriques du skin rail-contextuel (ambre #f09040)
REFERENCE_SKIN = DEFAULT_SKIN


def apply_skin_layout(shell, slug: str) -> None:
    """Homogénéise le chrome : layout rail-contextuel + accent thème ambre."""
    variant = get_concept(slug) or get_concept(REFERENCE_SKIN)
    if variant is None:
        return

    accent = theme_accent().name()
    module_bar = getattr(shell, "module_bar", None)
    agent_rail = getattr(shell, "agent_rail", None)
    stage = getattr(shell, "_stage_host", None)
    header = getattr(shell, "header", None)
    insight_rail = getattr(shell, "insight_rail", None)

    mod_h, rail_h = SKIN_ROW_HEIGHTS.get(REFERENCE_SKIN, (42, 42))

    if module_bar is not None:
        module_bar.setVisible(False)
        module_bar.setFixedHeight(mod_h)

    if agent_rail is not None:
        agent_rail.setVisible(False)
        agent_rail.setFixedHeight(rail_h)

    nav_two = getattr(shell, "nav_two_tier", None)
    if nav_two is not None:
        nav_two.setVisible(False)

    sidebar = getattr(shell, "expert_sidebar", None)
    if sidebar is not None:
        # Mode simple masque le rail ; le chrome chat peut être off sans retirer la nav.
        sidebar.setVisible(bool(getattr(shell, "_nav_visible", True)))

    if header is not None and hasattr(header, "agent_combo"):
        header.agent_combo.setVisible(
            slug == "chat-first" and not getattr(header, "_expert", False)
        )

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

    center = getattr(shell, "center_stage", None)
    if center is not None and hasattr(center, "_accent_line"):
        center._accent_line.setStyleSheet(f"background: {accent};")

    if hasattr(shell, "skin_selector"):
        shell.skin_selector.setToolTip(f"Thème d'accent — {variant.title} : {variant.tagline}")
