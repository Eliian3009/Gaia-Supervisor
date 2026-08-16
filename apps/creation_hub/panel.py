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

        tabs = QTabWidget()
        tabs.addTab(self._tab_photo(), "📷 Photo")
        tabs.addTab(self._tab_edit(), "✏ Retouche")
        tabs.addTab(self._tab_video(), "🎬 Vidéo")
        tabs.addTab(self._tab_music(), "🎵 Musique")
        tabs.addTab(self._tab_rework(), "🔄 Retravailler")
        self.body_layout.addWidget(tabs, 1)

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

        self.set_status("Choisissez un type de création ou ouvrez un studio détaillé.", True)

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
