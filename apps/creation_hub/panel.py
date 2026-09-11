"""Hub Studio V94 — image, 3D, voix, monde Unreal (par-dessus NavTwoTier)."""
from __future__ import annotations

import json
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from apps.base import BaseAppPanel
from core.studio_v94 import hub_tab_index
from ui.studio_flow_bar import attach_studio_flow

try:
    from core.gaia_common import CONFIG_PATH

    _CONFIG = Path(CONFIG_PATH)
except Exception:
    try:
        import gaia_common as gc

        _CONFIG = gc.GAIA_BASE / "config" / "gaia.json"
    except Exception:
        _CONFIG = Path("config/gaia.json")


class CreationHubPanel(BaseAppPanel):
    APP_ID = "creation_hub"
    TITLE = "Studio"
    DESCRIPTION = "Studio V94 — image, 3D, voix et monde Unreal en un flux."
    ICON = "🎨"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self._load_prefs()

    def _build_ui(self) -> None:
        attach_studio_flow(self, "creation_hub")

        prefs = QHBoxLayout()
        self.r18_toggle = QCheckBox("Contenu R18 (sans filtre)")
        self.r18_toggle.setToolTip("Désactive les garde-fous de contenu pour la génération d'images")
        self.r18_toggle.toggled.connect(self._save_prefs)
        prefs.addWidget(self.r18_toggle)

        prefs.addWidget(QLabel("Qualité"))
        self.quality = QComboBox()
        self.quality.addItems(["Rapide", "Équilibré", "Maximum"])
        self.quality.setCurrentIndex(1)
        self.quality.currentIndexChanged.connect(self._save_prefs)
        prefs.addWidget(self.quality)

        prefs.addWidget(QLabel("Fidélité"))
        self.fidelity = QSlider(Qt.Orientation.Horizontal)
        self.fidelity.setRange(0, 100)
        self.fidelity.setValue(70)
        self.fidelity.valueChanged.connect(self._save_prefs)
        prefs.addWidget(self.fidelity, 1)
        self.body_layout.addLayout(prefs)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._tab_open("imagegen", "Studio images — presets, seed, enrichissement LLM."), "🖼 Images")
        self.tabs.addTab(self._tab_open("studio3d", "Modèles STL locaux (CadQuery) et aperçu 3D."), "🧊 3D")
        self.tabs.addTab(self._tab_open("voice", "Synthèse vocale locale et périphériques audio."), "🔊 Voix")
        self.tabs.addTab(
            self._tab_open(
                "unreal",
                "Monde Unreal × Hermes — statut, C++, build (Trust=0). Pas WorldMonitor.",
            ),
            "🎮 Unreal",
        )
        self.tabs.addTab(self._tab_open("dreams", "Cycles oniriques et illustration locale."), "💭 Rêves")
        self.body_layout.addWidget(self.tabs, 1)

        self.set_status("Studio V94 — Images, 3D, Voix, Unreal (Médias) ou ouvrez un atelier.", True)

    def set_sub_tab(self, detail: str) -> None:
        """Onglet interne depuis NavTwoTier (Médias) ou alias V94."""
        idx = hub_tab_index(detail)
        if idx is not None and hasattr(self, "tabs"):
            self.tabs.setCurrentIndex(idx)

    def _tab_open(self, app_id: str, blurb: str) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(QLabel(blurb))
        btn = QPushButton(f"Ouvrir {app_id} →")
        btn.setObjectName(f"hub_open_{app_id}")
        btn.setToolTip(f"Ouvrir le panneau {app_id}")
        btn.clicked.connect(lambda _=False, a=app_id: self.open_app_requested.emit(a))
        lay.addWidget(btn)
        lay.addStretch()
        return w

    def _load_prefs(self) -> None:
        try:
            if _CONFIG.exists():
                data = json.loads(_CONFIG.read_text(encoding="utf-8"))
                cre = data.get("creation") or {}
                self.r18_toggle.setChecked(bool(cre.get("r18")))
                q = int(cre.get("quality", 1))
                self.quality.setCurrentIndex(max(0, min(2, q)))
                self.fidelity.setValue(int(cre.get("fidelity", 70)))
        except Exception:
            pass

    def _save_prefs(self) -> None:
        try:
            data = {}
            if _CONFIG.exists():
                data = json.loads(_CONFIG.read_text(encoding="utf-8"))
            data["creation"] = {
                "r18": self.r18_toggle.isChecked(),
                "quality": self.quality.currentIndex(),
                "fidelity": self.fidelity.value(),
            }
            _CONFIG.parent.mkdir(parents=True, exist_ok=True)
            _CONFIG.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception:
            pass
