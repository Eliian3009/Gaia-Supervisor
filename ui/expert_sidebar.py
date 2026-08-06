"""Sidebar expert — groupes repliables, navigation par cartes."""
from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from apps.registry import AppSpec, expert_nav_groups, panel_index
from ui.card_styles import C_ACCENT, C_LINE, C_MUTED, C_PANEL2, shell_qss, status_dot_style
from ui.controls import ModeSwitch


class NavModuleButton(QPushButton):
    """Bouton module dans un groupe de navigation."""

    def __init__(self, spec: AppSpec, panel_idx: int, parent=None):
        super().__init__(parent)
        self.app_id = spec.app_id
        self.panel_index = panel_idx
        self.setText(f"{spec.icon}  {spec.title}")
        self.setObjectName("nav_module")
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        if spec.description:
            self.setToolTip(spec.description[:200])


class NavGroupCard(QFrame):
    """Groupe de navigation repliable."""

    def __init__(self, title: str, specs: list[AppSpec], parent=None):
        super().__init__(parent)
        self.setObjectName("nav_group")
        self._expanded = True

        root = QVBoxLayout(self)
        root.setContentsMargins(8, 6, 8, 6)
        root.setSpacing(4)

        self._head = QWidget()
        head = QHBoxLayout(self._head)
        head.setContentsMargins(0, 0, 0, 0)
        head.setSpacing(4)
        self._title = QLabel(title)
        self._title.setObjectName("nav_group_title")
        self._title.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        head.addWidget(self._title, 1)
        self._count = QLabel(str(len(specs)))
        self._count.setStyleSheet(f"color:{C_MUTED}; font-size:9px;")
        self._count.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        head.addWidget(self._count)
        self._chevron = QPushButton("▾")
        self._chevron.setFixedSize(20, 20)
        self._chevron.setFlat(True)
        self._chevron.setStyleSheet(f"color:{C_MUTED}; font-size:9px; border:none;")
        self._chevron.clicked.connect(self._toggle)
        head.addWidget(self._chevron)
        self._head.mousePressEvent = self._on_head_click  # type: ignore[method-assign]
        root.addWidget(self._head)

        self._body = QWidget()
        self._body_layout = QVBoxLayout(self._body)
        self._body_layout.setContentsMargins(0, 2, 0, 0)
        self._body_layout.setSpacing(2)
        self._buttons: list[NavModuleButton] = []
        for spec in specs:
            idx = panel_index(spec.app_id)
            btn = NavModuleButton(spec, idx, self._body)
            self._body_layout.addWidget(btn)
            self._buttons.append(btn)
        root.addWidget(self._body)

    def buttons(self) -> list[NavModuleButton]:
        return self._buttons

    def _toggle(self) -> None:
        self._expanded = not self._expanded
        self._body.setVisible(self._expanded)
        self._chevron.setText("▾" if self._expanded else "▸")

    def _on_head_click(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._toggle()


class ExpertSidebar(QFrame):
    """Colonne gauche — identité, mode, thème, navigation groupée."""

    WIDTH = 268
    module_requested = pyqtSignal(int)  # panel index
    mode_changed = pyqtSignal(str)
    theme_cycle_requested = pyqtSignal()

    def __init__(self, initial_mode: str, theme_name: str, parent=None):
        super().__init__(parent)
        self.setObjectName("expert_sidebar")
        self.setFixedWidth(self.WIDTH)
        self._nav_buttons: list[NavModuleButton] = []
        self._button_group = QButtonGroup(self)
        self._button_group.setExclusive(True)
        self._build_ui(initial_mode, theme_name)

    def _build_ui(self, initial_mode: str, theme_name: str) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(10, 12, 10, 10)
        outer.setSpacing(8)

        # Identité
        brand = QLabel("Gaia")
        brand.setObjectName("brand")
        brand.setStyleSheet("font-size:26px; font-weight:700; letter-spacing:1px;")
        outer.addWidget(brand)
        sub = QLabel("Ga-ia · Opal")
        sub.setObjectName("title")
        sub.setStyleSheet(f"color:{C_ACCENT}; font-size:12px; font-weight:600;")
        outer.addWidget(sub)
        self.identity = QLabel("Compagnon local")
        self.identity.setStyleSheet(f"color:{C_MUTED}; font-size:10px;")
        self.identity.setWordWrap(True)
        outer.addWidget(self.identity)

        self.auto_badge = QLabel("Autopilot · OFF")
        self.auto_badge.setStyleSheet(
            f"color:{C_MUTED}; font-size:9px; padding:2px 8px; "
            f"background:{C_PANEL2}; border:1px solid {C_LINE}; border-radius:10px;"
        )
        outer.addWidget(self.auto_badge)

        # Mode
        mode_card = QFrame()
        mode_card.setObjectName("nav_group")
        mode_lay = QVBoxLayout(mode_card)
        mode_lay.setContentsMargins(8, 6, 8, 6)
        mode_lbl = QLabel("Interface")
        mode_lbl.setStyleSheet(f"color:{C_MUTED}; font-size:9px; font-weight:600;")
        mode_lay.addWidget(mode_lbl)
        self._mode_switch = ModeSwitch(initial_mode)
        self._mode_switch.setFixedWidth(self.WIDTH - 36)
        self._mode_switch.mode_changed.connect(self.mode_changed.emit)
        mode_lay.addWidget(self._mode_switch, 0, Qt.AlignmentFlag.AlignHCenter)
        outer.addWidget(mode_card)

        # Thème
        theme_row = QHBoxLayout()
        theme_lbl = QLabel("Thème")
        theme_lbl.setStyleSheet(f"color:{C_MUTED}; font-size:9px;")
        theme_row.addWidget(theme_lbl)
        self.theme_btn = QPushButton(theme_name)
        self.theme_btn.setObjectName("theme")
        self.theme_btn.clicked.connect(self.theme_cycle_requested.emit)
        theme_row.addWidget(self.theme_btn, 1)
        outer.addLayout(theme_row)

        nav_title = QLabel("📂 Modules")
        nav_title.setStyleSheet(f"color:{C_ACCENT}; font-size:11px; font-weight:700;")
        outer.addWidget(nav_title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        nav_body = QWidget()
        self._nav_layout = QVBoxLayout(nav_body)
        self._nav_layout.setContentsMargins(0, 0, 0, 0)
        self._nav_layout.setSpacing(6)
        self._rebuild_groups()
        self._nav_layout.addStretch()
        scroll.setWidget(nav_body)
        outer.addWidget(scroll, 1)

        # Cluster mini
        self.cluster_chip = QLabel("RJ45 · …")
        self.cluster_chip.setStyleSheet(
            f"color:{C_MUTED}; font-size:9px; padding:3px 8px; "
            f"background:{C_PANEL2}; border:1px solid {C_LINE}; border-radius:8px;"
        )
        outer.addWidget(self.cluster_chip)

    def _rebuild_groups(self) -> None:
        while self._nav_layout.count():
            item = self._nav_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
        self._nav_buttons.clear()
        for _btn in self._button_group.buttons():
            self._button_group.removeButton(_btn)

        for group_title, specs in expert_nav_groups():
            card = NavGroupCard(group_title, list(specs), self)
            self._nav_layout.addWidget(card)
            for btn in card.buttons():
                self._button_group.addButton(btn)
                btn.clicked.connect(lambda checked, i=btn.panel_index: self.module_requested.emit(i))
                self._nav_buttons.append(btn)

    def rebuild(self) -> None:
        self._rebuild_groups()

    def set_active_panel(self, panel_idx: int) -> None:
        for btn in self._nav_buttons:
            btn.setChecked(btn.panel_index == panel_idx)

    def set_active_app(self, app_id: str) -> None:
        idx = panel_index(app_id)
        self.set_active_panel(idx)

    def sync_mode(self, mode: str) -> None:
        if hasattr(self, "_mode_switch"):
            self._mode_switch.sync_mode(mode)

    def set_theme_label(self, name: str) -> None:
        self.theme_btn.setText(name)

    def set_autopilot_badge(self, on: bool) -> None:
        if on:
            self.auto_badge.setText("Autopilot · ON")
            self.auto_badge.setStyleSheet(
                "color:#5fd38a; font-size:9px; padding:2px 8px; "
                "background:rgba(95,211,138,0.12); border:1px solid #5fd38a; border-radius:10px;"
            )
        else:
            self.auto_badge.setText("Autopilot · OFF")
            self.auto_badge.setStyleSheet(
                f"color:{C_MUTED}; font-size:9px; padding:2px 8px; "
                f"background:{C_PANEL2}; border:1px solid {C_LINE}; border-radius:10px;"
            )

    def set_cluster_status(self, text: str, level: str = "idle") -> None:
        from ui.card_styles import STATUS_COLORS

        color = STATUS_COLORS.get(level, C_MUTED)
        self.cluster_chip.setText(text)
        self.cluster_chip.setStyleSheet(
            f"color:{color}; font-size:9px; padding:3px 8px; "
            f"background:{C_PANEL2}; border:1px solid {C_LINE}; border-radius:8px;"
        )

    def apply_theme(self, panel: str, line: str) -> None:
        from ui.card_styles import C_MUTED, shell_qss, sync_from_theme

        sync_from_theme()
        self.setStyleSheet(shell_qss(panel, line, border_side="right"))
        if hasattr(self, "identity"):
            self.identity.setStyleSheet(f"color:{C_MUTED}; font-size:10px;")

    @property
    def mode_switch(self) -> ModeSwitch:
        return self._mode_switch

    @property
    def nav_buttons(self) -> list[NavModuleButton]:
        return self._nav_buttons
