"""Hub Création — photo, vidéo, musique, retouches, R18."""
from __future__ import annotations

import json
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from apps.base import BaseAppPanel

try:
    import gaia_common as gc

    _CONFIG = gc.GAIA_BASE / "config" / "gaia.json"
except Exception:
    _CONFIG = Path("config/gaia.json")


class CreationHubPanel(BaseAppPanel):
    APP_ID = "creation_hub"
    TITLE = "Création"
    DESCRIPTION = "Images, vidéo, musique et retouches — réglages et affinage."
    ICON = "🎨"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self._load_prefs()

    def _build_ui(self) -> None:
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
        self.tabs.addTab(self._tab_photo(), "📷 Photo")
        self.tabs.addTab(self._tab_edit(), "✏ Retouche")
        self.tabs.addTab(self._tab_video(), "🎬 Vidéo")
        self.tabs.addTab(self._tab_music(), "🎵 Musique")
        self.tabs.addTab(self._tab_rework(), "🔄 Retravailler")
        self.body_layout.addWidget(self.tabs, 1)

        row = QHBoxLayout()
        for label, app_id in (
            ("Studio images", "imagegen"),
            ("Rêves", "dreams"),
            ("Voix / TTS", "voice"),
            ("Modèles 3D", "studio3d"),
        ):
            btn = QPushButton(label)
            btn.clicked.connect(lambda _, a=app_id: self.open_app_requested.emit(a))
            btn.setToolTip(f"Ouvrir le panneau {label}")
            row.addWidget(btn)
        self.body_layout.addLayout(row)

        self._refresh_create_status()

    def _refresh_create_status(self) -> None:
        try:
            from modules.gaia_rust_bridge import create_status

            st = create_status()
            backend = st.get("backend", "python")
            if st.get("available"):
                self.set_status(f"ComfyUI en ligne ({backend}). Studios prêts.", True)
            else:
                detail = st.get("detail") or "service local absent"
                self.set_status(
                    f"ComfyUI NON DISPONIBLE ({backend}) — {detail}. "
                    "Le studio images garde le pipeline Python.",
                    True,
                )
        except Exception:
            self.set_status("Choisissez un type de création ou ouvrez un studio détaillé.", True)

    def set_sub_tab(self, detail: str) -> None:
        """Selectionne l'onglet interne depuis la nav 2 niveaux (Création)."""
        idx = {"photo": 0, "editor": 1, "video": 2, "music": 3, "rework": 4,
               "player": 2}.get(str(detail))
        if idx is not None and hasattr(self, "tabs"):
            self.tabs.setCurrentIndex(idx)

    def _tab_photo(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(QLabel("Génération photo — presets, seed, enrichissement LLM."))
        btn = QPushButton("Ouvrir le studio images →")
        btn.setToolTip("Ouvrir le studio de génération d'images")
        btn.clicked.connect(lambda: self.open_app_requested.emit("imagegen"))
        lay.addWidget(btn)
        lay.addStretch()
        return w

    def _tab_edit(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(QLabel("Modification / inpainting / upscale d'une image existante."))
        btn = QPushButton("Ouvrir retouche (imagegen + HF) →")
        btn.setToolTip("Ouvrir le studio de retouche d'images")
        btn.clicked.connect(lambda: self.open_app_requested.emit("imagegen"))
        lay.addStretch()
        return w

    def _tab_video(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(QLabel("Génération et montage vidéo (pipeline local — bientôt)."))
        lay.addStretch()
        return w

    def _tab_music(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(QLabel("Synthèse vocale et pistes audio via le module Voix."))
        btn = QPushButton("Ouvrir Voix / TTS →")
        btn.setToolTip("Ouvrir le studio Voix / TTS")
        btn.clicked.connect(lambda: self.open_app_requested.emit("voice"))
        lay.addWidget(btn)
        lay.addStretch()
        return w

    def _tab_rework(self) -> QWidget:
        w = QWidget()
        lay = QFormLayout(w)
        lay.addRow("Source", QComboBox())
        lay.addRow(QLabel("Reprendre une création précédente (galerie 🎨) avec nouveaux réglages."))
        btn = QPushButton("Ouvrir galerie créations")
        btn.setToolTip("Ouvrir la galerie des créations (tiroir 🎨)")
        btn.clicked.connect(lambda: self.set_status("Utilisez le tiroir 🎨 en haut à droite.", True))
        lay.addRow(btn)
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
