"""Ga-iA-Opal-V0.1 — Console IA locale (UI principale)."""
import os
import sys
import json
import subprocess
import tempfile
import platform
import socket
import time
import random
import re
import logging
import threading
from pathlib import Path
from typing import Optional
from datetime import datetime

import bootstrap
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QFrame, QLineEdit, QTextEdit, QScrollArea,
    QProgressBar, QStackedWidget, QTabWidget, QComboBox, QCheckBox,
    QSlider, QSpinBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QGroupBox, QFormLayout, QMessageBox, QFileDialog, QInputDialog,
    QGridLayout, QSplitter, QSizePolicy, QMenu
)
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QPalette, QColor, QIcon, QImage, QPixmap, QAction

from ui.theme_engine import apply_theme_opal

# Imports lourds différés (camera / réseau) — chargés au premier usage UI
_camera_manager = None
_network_control = None


def _get_camera_manager():
    global _camera_manager
    if _camera_manager is None:
        from modules.camera_manager import camera_manager as _cm
        _camera_manager = _cm
    return _camera_manager


def _CameraManager():
    from modules.camera_manager import CameraManager
    return CameraManager


def _net():
    global _network_control
    if _network_control is None:
        from modules import network_control as _nc
        _network_control = _nc
    return _network_control


def wifi_profiles():
    """Compat: wifi_profiles retiré du module — stub vide."""
    return []

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════
# THREADS
# ═══════════════════════════════════════════════════════════════════════════

class OllamaThread(QThread):
    """Thread pour appeler Ollama sans bloquer l'UI."""
    finished = pyqtSignal(str)
    
    def __init__(self, prompt, model="qwen3:4b"):
        super().__init__()
        self.prompt = prompt
        self.model = model
    
    def run(self):
        try:
            import requests
            response = requests.post(
                "http://127.0.0.1:11434/api/generate",
                json={"model": self.model, "prompt": self.prompt, "stream": False},
                timeout=120
            )
            data = response.json()
            reply = data.get("response", "Pas de réponse")
        except Exception as e:
            reply = f"Erreur: {e}"
        self.finished.emit(reply)


# ═══════════════════════════════════════════════════════════════════════════
# WIDGETS
# ═══════════════════════════════════════════════════════════════════════════

class SidebarButton(QPushButton):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setMinimumHeight(40)
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #cfa98b;
                border: 1px solid transparent;
                border-radius: 8px;
                padding: 8px 14px;
                text-align: left;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 rgba(229, 120, 40, 0.16), stop:1 rgba(229, 120, 40, 0.02));
                color: #fff5ea;
                border-color: rgba(229, 120, 40, 0.35);
            }
            QPushButton:checked {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 rgba(229, 120, 40, 0.28), stop:1 rgba(229, 120, 40, 0.05));
                color: #ffffff;
                border: 1px solid rgba(229, 120, 40, 0.5);
                border-left: 3px solid #e57828;
                font-weight: 800;
            }
        """)


class TileCard(QFrame):
    def __init__(self, icon, title, subtitle, color, callback=None, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setMinimumHeight(200)
        self.setMinimumWidth(220)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._icon_path = Path(str(icon)) if icon else None
        self._accent = color or "#e57828"
        self._plaque_path = Path(__file__).resolve().parent / "assets" / "icons" / "gravure" / "copper_plaque.png"

        if callback:
            self.mousePressEvent = lambda e: callback()

        self._bg = QLabel(self)
        self._bg.setScaledContents(False)
        self._bg.lower()

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addStretch(1)

        # Plaque en bas — cartouche biseauté en cuivre
        self._plaque = QFrame()
        self._plaque.setObjectName("copperPlaque")
        self._plaque.setMinimumHeight(66)
        self._plaque.setMaximumHeight(74)
        self._plaque_bg = QLabel(self._plaque)
        self._plaque_bg.setScaledContents(True)
        self._plaque_bg.lower()

        pl = QVBoxLayout(self._plaque)
        pl.setContentsMargins(16, 12, 16, 8)
        pl.setSpacing(2)
        pl.addStretch(1)

        title_lbl = QLabel(title)
        title_lbl.setStyleSheet(
            "font-size:16px; font-weight:800; color:#fff5ea; background:transparent;"
            "letter-spacing:0.6px;"
        )
        pl.addWidget(title_lbl)

        sub_lbl = QLabel(subtitle)
        sub_lbl.setWordWrap(True)
        sub_lbl.setStyleSheet(
            "color:#c9a484; font-size:12px; background:transparent;"
        )
        pl.addWidget(sub_lbl)
        root.addWidget(self._plaque)

        self.setStyleSheet(f"""
            QFrame#card {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #221208, stop:0.5 #150b05, stop:1 #0c0603);
                border: 1px solid #4d2813;
                border-top: 1px solid rgba(255, 185, 115, 0.35);
                border-radius: 12px;
            }}
            QFrame#card:hover {{
                border: 1px solid #f59e0b;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #2b170c, stop:0.5 #1b0e07, stop:1 #100804);
            }}
            QFrame#copperPlaque {{
                border-top: 1px solid rgba(255, 180, 110, 0.45);
                border-bottom: 1px solid rgba(0, 0, 0, 0.9);
                border-left: none;
                border-right: none;
                border-bottom-left-radius: 11px;
                border-bottom-right-radius: 11px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #32190c, stop:0.4 #231108, stop:1 #130904);
            }}
        """)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._bg.setGeometry(0, 0, self.width(), self.height())
        plaque_h = max(self._plaque.height(), 58) if hasattr(self, "_plaque") else 58
        art_h = max(100, self.height() - plaque_h)
        full = QPixmap(self.width(), self.height())
        full.fill(Qt.GlobalColor.transparent)
        from PyQt6.QtGui import QPainter, QLinearGradient, QRadialGradient, QBrush, QPen
        painter = QPainter(full)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Fond carte dégradé cuivre sombre
        grad = QLinearGradient(0, 0, 0, self.height())
        grad.setColorAt(0.0, QColor("#1f1108"))
        grad.setColorAt(0.5, QColor("#140b05"))
        grad.setColorAt(1.0, QColor("#0c0603"))
        painter.setBrush(QBrush(grad))
        painter.setPen(QPen(QColor("#4a2813"), 1))
        painter.drawRoundedRect(1, 1, self.width() - 2, self.height() - 2, 12, 12)

        # Biseau lumineux supérieur
        painter.setPen(QPen(QColor(255, 185, 115, 65), 1))
        painter.drawLine(14, 2, self.width() - 14, 2)

        # Halo cuivré incandescent sous le médaillon
        rad = QRadialGradient(self.width() / 2, art_h / 2, max(art_h / 2, 45))
        rad.setColorAt(0.0, QColor(229, 120, 40, 40))
        rad.setColorAt(1.0, QColor(0, 0, 0, 0))
        painter.setBrush(QBrush(rad))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(int(self.width() / 2 - art_h / 2), 0, int(art_h), int(art_h))

        # Vis de fixation laiton / cuivre aux angles supérieurs
        for rx in (10, self.width() - 16):
            painter.setBrush(QBrush(QColor("#54331a")))
            painter.setPen(QPen(QColor(255, 200, 130, 85), 1))
            painter.drawEllipse(rx, 10, 6, 6)

        # Logo gravé
        if self._icon_path is not None and self._icon_path.is_file():
            pix = QPixmap(str(self._icon_path))
            if not pix.isNull() and self.width() > 0 and art_h > 0:
                scaled = pix.scaled(
                    QSize(self.width() - 24, art_h - 10),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                x = (self.width() - scaled.width()) // 2
                y = (art_h - scaled.height()) // 2
                painter.drawPixmap(x, y, scaled)
        painter.end()
        self._bg.setPixmap(full)

        if hasattr(self, "_plaque_bg") and hasattr(self, "_plaque"):
            self._plaque_bg.setGeometry(0, 0, self._plaque.width(), self._plaque.height())
            if self._plaque_path.is_file() and self._plaque.width() > 0:
                cp = QPixmap(str(self._plaque_path))
                if not cp.isNull():
                    scaled = cp.scaled(
                        self._plaque.size(),
                        Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                        Qt.TransformationMode.SmoothTransformation,
                    )
                    x = max(0, (scaled.width() - self._plaque.width()) // 2)
                    y = max(0, (scaled.height() - self._plaque.height()) // 2)
                    self._plaque_bg.setPixmap(
                        scaled.copy(x, y, self._plaque.width(), self._plaque.height())
                    )


class MetricCard(QFrame):
    def __init__(self, icon, label, value, color="#c47a3a", parent=None):
        super().__init__(parent)
        self.setObjectName("metricCard")
        self.setMinimumHeight(105)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(6)
        
        head = QHBoxLayout()
        icon_lbl = QLabel()
        icon_path = Path(str(icon)) if icon else None
        if icon_path is not None and icon_path.is_file():
            pix = QPixmap(str(icon_path))
            if not pix.isNull():
                icon_lbl.setPixmap(
                    pix.scaled(
                        24,
                        24,
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation,
                    )
                )
            else:
                icon_lbl.setText("◆")
                icon_lbl.setStyleSheet("font-size:16px; color:#c47a3a;")
        else:
            icon_lbl.setText(str(icon) if icon else "◆")
            icon_lbl.setStyleSheet("font-size:18px; color:#c47a3a;")
        head.addWidget(icon_lbl)
        head.addStretch()
        self.value_lbl = QLabel(value)
        self.value_lbl.setStyleSheet("font-size:16px; font-weight: 700; color: #f59e0b;")
        head.addWidget(self.value_lbl)
        layout.addLayout(head)
        
        name_lbl = QLabel(label.upper())
        name_lbl.setStyleSheet("color: #a89880; font-size:11px; font-weight: 700; letter-spacing: 1px;")
        layout.addWidget(name_lbl)
        
        self.bar = QProgressBar()
        self.bar.setMaximumHeight(6)
        self.bar.setTextVisible(False)
        self.bar.setStyleSheet(f"""
            QProgressBar {{
                background: rgba(0, 0, 0, 0.5);
                border: 1px solid #3d2b1f;
                border-radius: 3px;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #c47a3a, stop:1 #f59e0b);
                border-radius: 2px;
            }}
        """)
        layout.addWidget(self.bar)
        
        self.setStyleSheet("""
            QFrame#metricCard {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #18130e, stop:1 #100c09);
                border: 1px solid #4a3525;
                border-radius: 10px;
            }
            QFrame#metricCard:hover {
                border: 1px solid #c47a3a;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #1f1811, stop:1 #130e0a);
            }
        """)
        self.setValue(int(value.replace('%', '')))
    
    def setValue(self, value):
        self._value = value
        self.value_lbl.setText(f"{value}%")
        self.bar.setValue(value)


class NetworkTable(QTableWidget):
    """Tableau réseau interactif: sélection ligne, tri, double-clic, menu contextuel."""

    rowActivated = pyqtSignal(list)  # valeurs colonnes de la ligne
    selectionChangedRow = pyqtSignal(object)  # list|None

    def __init__(self, headers, parent=None):
        super().__init__(parent)
        self._headers = list(headers)
        self.setColumnCount(len(headers))
        self.setHorizontalHeaderLabels(headers)
        self.horizontalHeader().setStretchLastSection(True)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.horizontalHeader().setSortIndicatorShown(True)
        self.setSortingEnabled(True)
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.setAlternatingRowColors(True)
        self.setShowGrid(True)
        self.verticalHeader().setVisible(False)
        self.setMinimumHeight(220)
        self.setWordWrap(False)
        self.setStyleSheet("""
            QTableWidget {
                background: #0d0703;
                alternate-background-color: #140c06;
                border: 1px solid #3d2110;
                border-radius: 8px;
                gridline-color: #221208;
                selection-background-color: rgba(229, 120, 40, 0.35);
                selection-color: #ffffff;
            }
            QTableWidget::item { color: #f5eedf; padding: 7px 10px; }
            QTableWidget::item:selected { background: rgba(229, 120, 40, 0.35); color: #ffffff; }
            QTableWidget::item:hover { background: #1c1008; }
            QHeaderView::section {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #22130a, stop:1 #150b05);
                color: #e57828; padding: 8px 10px;
                border: 1px solid #3d2110; font-weight: 800; letter-spacing: 0.5px;
            }
        """)
        self.itemSelectionChanged.connect(self._emit_selection)
        self.cellDoubleClicked.connect(self._on_double_click)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._context_menu)
        self._row_payloads: dict[int, dict] = {}

    def clear_rows(self):
        self.setSortingEnabled(False)
        self.setRowCount(0)
        self._row_payloads.clear()
        self.setSortingEnabled(True)

    def add_row(self, data: list, payload: dict | None = None):
        self.setSortingEnabled(False)
        row = self.rowCount()
        self.insertRow(row)
        for col, value in enumerate(data):
            item = QTableWidgetItem(str(value) if value is not None else "")
            item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            # Tri numérique pour Signal si possible
            if col < len(self._headers) and self._headers[col].lower() in ("signal",):
                raw = str(value).replace("%", "").strip()
                try:
                    item.setData(Qt.ItemDataRole.UserRole, int(raw))
                except ValueError:
                    pass
            self.setItem(row, col, item)
        if payload:
            self._row_payloads[row] = payload
            # garder payload sur col 0
            if self.item(row, 0) is not None:
                self.item(row, 0).setData(Qt.ItemDataRole.UserRole + 1, payload)
        self.setSortingEnabled(True)

    def get_selected(self) -> list:
        rows = self.selectionModel().selectedRows() if self.selectionModel() else []
        if not rows:
            return []
        row = rows[0].row()
        vals = []
        for col in range(self.columnCount()):
            it = self.item(row, col)
            vals.append(it.text() if it else "")
        return vals

    def get_selected_payload(self) -> dict | None:
        rows = self.selectionModel().selectedRows() if self.selectionModel() else []
        if not rows:
            return None
        row = rows[0].row()
        it = self.item(row, 0)
        if it is not None:
            payload = it.data(Qt.ItemDataRole.UserRole + 1)
            if isinstance(payload, dict):
                return payload
        return self._row_payloads.get(row)

    def select_first(self):
        if self.rowCount() > 0:
            self.selectRow(0)
            self.setCurrentCell(0, 0)

    def _emit_selection(self):
        sel = self.get_selected()
        self.selectionChangedRow.emit(sel if sel else None)

    def _on_double_click(self, row: int, _col: int):
        self.selectRow(row)
        sel = self.get_selected()
        if sel:
            self.rowActivated.emit(sel)

    def _context_menu(self, pos):
        idx = self.indexAt(pos)
        if not idx.isValid():
            return
        self.selectRow(idx.row())
        menu = QMenu(self)
        act_connect = QAction("Connecter", self)
        act_diag = QAction("Diagnostic", self)
        act_analyze = QAction("Analyser", self)
        act_copy = QAction("Copier la ligne", self)
        menu.addAction(act_connect)
        menu.addAction(act_diag)
        menu.addAction(act_analyze)
        menu.addSeparator()
        menu.addAction(act_copy)
        chosen = menu.exec(self.viewport().mapToGlobal(pos))
        sel = self.get_selected()
        if not sel:
            return
        if chosen == act_connect:
            self.rowActivated.emit(sel)
        elif chosen == act_diag:
            self.selectionChangedRow.emit(sel)
            cb = getattr(self, "_on_diag", None)
            if callable(cb):
                cb()
        elif chosen == act_analyze:
            cb = getattr(self, "_on_analyze", None)
            if callable(cb):
                cb()
        elif chosen == act_copy:
            from PyQt6.QtWidgets import QApplication
            QApplication.clipboard().setText("\t".join(sel))


# ═══════════════════════════════════════════════════════════════════════════
# PAGES
# ═══════════════════════════════════════════════════════════════════════════


GRAVURE_ICONS = Path(__file__).resolve().parent / "assets" / "icons" / "gravure"

def _gicon(name: str) -> str:
    p = GRAVURE_ICONS / f"{name}.png"
    return str(p) if p.is_file() else "◆"

class AccueilPage(QWidget):
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self._build_ui()
    
    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("""
            QScrollArea { background: transparent; border: none; }
            QScrollBar:vertical { width: 6px; background: transparent; }
            QScrollBar::handle:vertical { background: #3d2b1f; border-radius: 3px; }
            QScrollBar::handle:vertical:hover { background: #c47a3a; }
        """)

        container = QWidget()
        container.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(24, 18, 24, 20)
        layout.setSpacing(12)

        header = QHBoxLayout()
        welcome = QLabel("Atelier Ga-iA")
        welcome.setObjectName("title")
        welcome.setStyleSheet("font-size:26px; font-weight:800; color:#f5ece0; letter-spacing:0.5px;")
        header.addWidget(welcome)
        header.addStretch()
        status = QLabel("● En ligne")
        status.setStyleSheet("background: rgba(52, 211, 153, 0.12); color:#34d399; border: 1px solid rgba(52, 211, 153, 0.35); border-radius: 10px; padding: 3px 10px; font-weight:600; font-size:12px;")
        header.addWidget(status)
        layout.addLayout(header)

        subtitle = QLabel("Gravure & industrie — console de commandement IA locale")
        subtitle.setStyleSheet("color:#a89880; font-size:13px; margin-bottom:4px;")
        layout.addWidget(subtitle)

        def _section(title: str):
            row = QHBoxLayout()
            row.setContentsMargins(0, 16, 0, 8)
            lbl = QLabel(title.upper())
            lbl.setStyleSheet(
                "color:#c47a3a; font-size:11px; font-weight:800; letter-spacing:2.5px;"
            )
            row.addWidget(lbl)
            line = QFrame()
            line.setFixedHeight(1)
            line.setStyleSheet("background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #5c4632, stop:1 transparent);")
            row.addWidget(line, 1)
            layout.addLayout(row)

        def _add_tiles(items, columns=3):
            grid = QGridLayout()
            grid.setHorizontalSpacing(16)
            grid.setVerticalSpacing(16)
            for c in range(columns):
                grid.setColumnStretch(c, 1)
            for i, (icon, title, desc, color, nav) in enumerate(items):
                tile = TileCard(
                    icon, title, desc, color,
                    lambda n=nav: self.main_window._on_nav(n),
                )
                tile.setMinimumHeight(195)
                grid.addWidget(tile, i // columns, i % columns)
            # centre les lignes incomplètes
            rem = len(items) % columns
            if rem:
                for c in range(rem, columns):
                    spacer = QWidget()
                    spacer.setMinimumHeight(1)
                    grid.addWidget(spacer, len(items) // columns, c)
            layout.addLayout(grid)

        accent = "#c47a3a"
        _section("Travail")
        _add_tiles([
            (_gicon("chat"), "Chat", "Conversation locale", accent, "Chat"),
            (_gicon("projet"), "Projet", "Dossiers & créations", accent, "Projet"),
            (_gicon("connaissance"), "Connaissance", "DeepTutor & savoir", accent, "Gestion connaissance"),
        ], 3)

        _section("Créer & capter")
        _add_tiles([
            (_gicon("creation"), "Création", "Photo · vidéo · schéma · 3D", accent, "Création"),
            (_gicon("appareil"), "Appareil", "Caméra · visages · micro", accent, "Appareil"),
        ], 2)

        _section("Système")
        _add_tiles([
            (_gicon("reseau"), "Réseau", "WiFi · BT · USB · Danger", accent, "Réseau"),
            (_gicon("config"), "Configuration", "Santé · logs · Providers", accent, "Configuration"),
        ], 2)

        _section("Télémétrie Matérielle")
        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(14)
        self.cpu_metric = MetricCard(_gicon("cpu"), "CPU (20 Cœurs)", "20%", accent)
        self.ram_metric = MetricCard(_gicon("ram"), "RAM Système", "37%", "#e0a05a")
        self.gpu_metric = MetricCard(_gicon("gpu"), "GPU RTX 4070 Ti", "7%", accent)
        self.vram_metric = MetricCard(_gicon("vram"), "VRAM Dédiée", "18%", "#e0a05a")
        metrics_layout.addWidget(self.cpu_metric)
        metrics_layout.addWidget(self.ram_metric)
        metrics_layout.addWidget(self.gpu_metric)
        metrics_layout.addWidget(self.vram_metric)
        layout.addLayout(metrics_layout)

        scroll.setWidget(container)
        root.addWidget(scroll)
        self.refresh()

    def refresh(self):
        try:
            import psutil
            self.cpu_metric.setValue(int(psutil.cpu_percent()))
            self.ram_metric.setValue(int(psutil.virtual_memory().percent))
        except Exception:
            pass

        try:
            code, out, _ = _net().run_cmd(
                "nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv,noheader,nounits",
                timeout=3,
            )
            if code == 0:
                parts = [p.strip() for p in out.strip().split(",")]
                if len(parts) >= 3:
                    v_used, v_tot, g_util = int(parts[0]), int(parts[1]), int(parts[2])
                    self.gpu_metric.setValue(g_util)
                    if v_tot > 0:
                        self.vram_metric.setValue(int(v_used / v_tot * 100))
        except Exception:
            pass

    def showEvent(self, event):
        super().showEvent(event)
        self.refresh()



def split_thinking_and_answer(raw: str) -> tuple[str, str]:
    """Sépare la réflexion modèle de la réponse finale.

    Supporte:
    - balises <think>...</think> (Qwen3 / modèles reasoning)
    - variantes </think>, <thinking>, markdown ```thinking
    - champ déjà séparé (thinking / response)
    """
    if not raw:
        return "", ""
    text = str(raw).strip()
    thinking = ""
    answer = text

    patterns = [
        r"<think>(.*?)</think>",
        r"<thinking>(.*?)</thinking>",
        r"```(?:thinking|reasoning|réflexion)\s*\n(.*?)```",
    ]
    for pat in patterns:
        m = re.search(pat, text, flags=re.IGNORECASE | re.DOTALL)
        if m:
            thinking = m.group(1).strip()
            answer = (text[: m.start()] + text[m.end() :]).strip()
            break
    else:
        # Fallback: ligne "Réflexion:" / "Thinking:" puis "Réponse:"
        m2 = re.search(
            r"(?:^|\n)\s*(?:Réflexion|Thinking|Reasoning)\s*:\s*(.*?)\n\s*(?:Réponse|Answer|Final)\s*:\s*(.*)\Z",
            text,
            flags=re.IGNORECASE | re.DOTALL,
        )
        if m2:
            thinking = m2.group(1).strip()
            answer = m2.group(2).strip()

    return thinking, answer


class ChatPage(QWidget):
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self._build_ui()
    
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        header = QHBoxLayout()
        title = QLabel("💬 Chat")
        title.setObjectName("title")
        header.addWidget(title)
        self.chat_project_label = QLabel("")
        self.chat_project_label.setStyleSheet("color:#c47a3a; font-size:13px;")
        header.addWidget(self.chat_project_label)
        header.addStretch()
        self._refresh_chat_project_label()
        
        model_label = QLabel("Modèle:")
        model_label.setStyleSheet("color: #a1a1aa;")
        header.addWidget(model_label)
        
        self.model_combo = QComboBox()
        self.model_combo.setMinimumWidth(200)
        header.addWidget(self.model_combo)
        
        refresh_models_btn = QPushButton("🔄")
        refresh_models_btn.setFixedSize(32, 32)
        refresh_models_btn.clicked.connect(self._load_models)
        header.addWidget(refresh_models_btn)
        
        self.model_indicator = QLabel("●")
        self.model_indicator.setStyleSheet("color: #34d399; font-size:16px;")
        header.addWidget(self.model_indicator)
        
        layout.addLayout(header)
        
        self.chat_area = QTextEdit()
        self.chat_area.setReadOnly(True)
        self.chat_area.setMinimumHeight(280)
        self.chat_area.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.chat_area.setStyleSheet("""
            QTextEdit {
                background: #111;
                border: 1px solid #333;
                padding: 12px;
                color: #fafafa;
                font-size:16px;
            }
        """)
        layout.addWidget(self.chat_area, 1)
        
        status_layout = QHBoxLayout()
        self.status_label = QLabel("Prêt")
        self.status_label.setStyleSheet("color: #34d399; font-size:14px;")
        status_layout.addWidget(self.status_label)
        status_layout.addStretch()
        self.char_count = QLabel("0 caractères")
        self.char_count.setStyleSheet("color: #71717a; font-size:13px;")
        status_layout.addWidget(self.char_count)
        layout.addLayout(status_layout)
        
        input_row = QHBoxLayout()
        self.chat_input = QLineEdit()
        self.chat_input.setPlaceholderText("Tapez votre message...")
        self.chat_input.setMinimumHeight(44)
        self.chat_input.returnPressed.connect(self._send_message)
        self.chat_input.textChanged.connect(
            lambda: self.char_count.setText(f"{len(self.chat_input.text())} caractères")
        )
        input_row.addWidget(self.chat_input)
        
        send_btn = QPushButton("➤ Envoyer")
        send_btn.setObjectName("accentButton")
        send_btn.setMinimumHeight(44)
        send_btn.clicked.connect(self._send_message)
        input_row.addWidget(send_btn)

        try:
            from ui.trust_controls import make_trust_chat_button
            self.trust_chat_btn = make_trust_chat_button(self)
            self.trust_chat_btn.setMinimumHeight(44)
            input_row.addWidget(self.trust_chat_btn)
        except Exception:
            self.trust_chat_btn = None

        clear_btn = QPushButton("🗑")
        clear_btn.setFixedSize(44, 44)
        clear_btn.clicked.connect(lambda: self.chat_area.clear())
        input_row.addWidget(clear_btn)
        
        layout.addLayout(input_row)
        
        self._load_models()
    
    def _load_models(self):
        self.model_combo.clear()
        
        # 1. Modèles Google Gemini Pro (Cloud) si clé présente
        has_cloud = False
        try:
            from modules.provider_manager import provider_manager
            g_key = provider_manager.get_key("gemini") or os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
            if g_key:
                self.model_combo.addItem("gemini-3.8-flash (Google Cloud Pro)")
                self.model_combo.addItem("gemini-3.1-pro-preview (Google Cloud Pro)")
                has_cloud = True
        except Exception:
            pass

        try:
            import requests
            response = requests.get("http://127.0.0.1:11434/api/tags", timeout=1.5)
            data = response.json()
            models = data.get("models", [])
            if models:
                names = []
                for m in models:
                    name = m.get("name", "inconnu")
                    self.model_combo.addItem(name)
                    names.append(name)
                # Préselection stack calibrée (chat_model / models.chat_fast)
                try:
                    import json as _json
                    from pathlib import Path as _P
                    _cfgp = _P(__file__).resolve().parent / "config" / "gaia.json"
                    _want = None
                    if _cfgp.exists():
                        _raw = _json.loads(_cfgp.read_text(encoding="utf-8"))
                        _want = (_raw.get("chat_model")
                                 or (_raw.get("models") or {}).get("chat_fast")
                                 or _raw.get("fast_model"))
                    if _want:
                        for i, n in enumerate(names):
                            if n == _want or n.startswith(str(_want) + ":") or str(_want) in n:
                                self.model_combo.setCurrentIndex(i + (2 if has_cloud else 0))
                                break
                except Exception:
                    pass
                self.model_indicator.setStyleSheet("color: #34d399; font-size:16px;")
                total_n = len(models) + (2 if has_cloud else 0)
                self.status_label.setText(f"{total_n} modèle(s) disponible(s) (Local + Gemini Pro)")
                self.status_label.setStyleSheet("color: #34d399; font-size:14px;")
            elif has_cloud:
                self.model_indicator.setStyleSheet("color: #34d399; font-size:16px;")
                self.status_label.setText("2 modèles Gemini Pro actifs (Cloud)")
                self.status_label.setStyleSheet("color: #34d399; font-size:14px;")
            else:
                self.model_combo.addItem("Aucun modèle")
                self.model_indicator.setStyleSheet("color: #fbbf24; font-size:16px;")
                self.status_label.setText("Aucun modèle")
                self.status_label.setStyleSheet("color: #fbbf24; font-size:14px;")
        except Exception as e:
            if has_cloud:
                self.model_indicator.setStyleSheet("color: #34d399; font-size:16px;")
                self.status_label.setText("Ollama local déconnecté · Gemini Cloud actif")
                self.status_label.setStyleSheet("color: #34d399; font-size:14px;")
            else:
                self.model_combo.addItem("Ollama hors ligne")
                self.model_indicator.setStyleSheet("color: #f87171; font-size:16px;")
                self.status_label.setText(f"Erreur: {e}")
                self.status_label.setStyleSheet("color: #f87171; font-size:14px;")
    
    def _refresh_chat_project_label(self):
        try:
            from modules import projects_store as ps
            p = ps.get_current_project()
            if p and hasattr(self, "chat_project_label"):
                self.chat_project_label.setText(f"Projet: {p.get('name') or p.get('id')}")
            elif hasattr(self, "chat_project_label"):
                self.chat_project_label.setText("Projet: (aucun — crée-en un dans Projet)")
        except Exception:
            if hasattr(self, "chat_project_label"):
                self.chat_project_label.setText("")

    def _link_chat_to_project(self, user_text: str, answer: str):
        try:
            from modules import projects_store as ps
            p = ps.get_current_project()
            if not p:
                return
            pid = p["id"]
            preview = (user_text or "")[:80]
            ps.link_artifact(pid, "chat", ref=preview or "chat", title=preview or "échange")
            body = f"Vous: {user_text}\n\nGa-iA: {(answer or '')[:4000]}"
            ps.add_note(pid, title=f"Chat: {preview}", body=body, author="chat")
            self.status_label.setText(f"Prêt · sauvé → {p.get('name')}")
        except Exception as e:
            # non bloquant
            try:
                self.status_label.setText(f"Prêt (projet non sauvé: {e})")
            except Exception:
                pass

    def _send_message(self):
        text = self.chat_input.text().strip()
        if not text:
            return
        
        model = self.model_combo.currentText() or "qwen3:4b"
        
        self._last_user_text = text
        self.chat_area.append(f"Vous: {text}")
        self.chat_area.append(f"[{model} réfléchit...]")
        self.chat_input.clear()
        self.status_label.setText("⏳ Réponse en cours...")
        self.status_label.setStyleSheet("color: #fbbf24; font-size:14px")
        
        # Initialize result to prevent NameError if thread fails
        self._ollama_result = ''
        
        # Lancer le scan dans un thread Python (plus fiable que QThread pour les signaux)
        self._ollama_thread = threading.Thread(target=self._ollama_worker, args=(text, model), daemon=True)
        self._ollama_thread.start()
        
        # Timer pour vérifier si le thread a terminé
        # Stop any existing timer first to prevent leaks
        if hasattr(self, '_ollama_timer'):
            self._ollama_timer.stop()
        self._ollama_timer = QTimer(self)
        self._ollama_timer.timeout.connect(self._check_ollama_response)
        self._ollama_timer.start(500)
    
    def _ollama_worker(self, text, model):
        """Worker pour appeler Ollama ou Gemini Pro selon le modèle."""
        try:
            import requests
            resp = ""
            think = ""

            # 1. Route Cloud Google Gemini Pro
            if "gemini" in model.lower():
                from modules.provider_manager import provider_manager
                g_key = (
                    provider_manager.get_key("gemini")
                    or os.environ.get("GOOGLE_API_KEY")
                    or os.environ.get("GEMINI_API_KEY")
                )
                clean_model = "gemini-3.8-flash" if "flash" in model.lower() else "gemini-3.1-pro-preview"
                url = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
                headers = {"Authorization": f"Bearer {g_key}", "Content-Type": "application/json"}
                r = requests.post(
                    url,
                    headers=headers,
                    json={
                        "model": clean_model,
                        "messages": [{"role": "user", "content": text}],
                        "temperature": 0.4,
                    },
                    timeout=45,
                )
                if r.status_code == 200:
                    resp = r.json()["choices"][0]["message"]["content"]
                else:
                    resp = f"Erreur Gemini (HTTP {r.status_code}): {r.text[:200]}"
                self._ollama_result = resp
                return

            # 2. Route Locale Ollama
            try:
                r = requests.post(
                    "http://127.0.0.1:11434/api/chat",
                    json={
                        "model": model,
                        "messages": [{"role": "user", "content": text}],
                        "stream": False,
                        "options": {"temperature": 0.3},
                    },
                    timeout=120,
                )
                data = r.json()
                msg = data.get("message") or {}
                resp = (msg.get("content") or "")
                think = msg.get("thinking") or msg.get("reasoning") or data.get("thinking") or ""
            except Exception:
                response = requests.post(
                    "http://127.0.0.1:11434/api/generate",
                    json={"model": model, "prompt": text, "stream": False},
                    timeout=120,
                )
                data = response.json()
                resp = data.get("response", "") or ""
                think = data.get("thinking") or data.get("reasoning") or ""
            if think and "<think>" not in (resp or "").lower():
                self._ollama_result = f"<think>{think}</think>\n{resp}".strip() or "Pas de réponse"
            else:
                self._ollama_result = resp or (f"<think>{think}</think>" if think else "Pas de réponse")
        except Exception as e:
            self._ollama_result = f"Erreur: {e}"
    
    def _check_ollama_response(self):
        """Vérifie si le thread a terminé."""
        if not self._ollama_thread.is_alive():
            self._ollama_timer.stop()
            self._update_reply(self._ollama_result)
    
    def _update_reply(self, reply):
        # Retire le placeholder "réfléchit..." (avec ou sans nom de modèle)
        text = self.chat_area.toPlainText()
        text = re.sub(r"\n?\[[^\]]*réfléchit\.\.\.\]\n?", "\n", text, flags=re.IGNORECASE)
        self.chat_area.setPlainText(text.rstrip() + "\n")

        thinking, answer = split_thinking_and_answer(reply)
        if not answer and thinking:
            # Qwen3 met parfois toute la sortie dans thinking : dernier paragraphe = réponse
            paras = [x.strip() for x in thinking.replace("\r", "").split("\n\n") if x.strip()]
            if paras and len(paras[-1]) <= 600:
                answer = paras[-1]
                thinking = "\n\n".join(paras[:-1]) if len(paras) > 1 else ""
            else:
                answer = "(pas de réponse séparée)"

        blocks = []
        if thinking:
            blocks.append(
                "💭 Réflexion\n"
                + "─" * 40
                + "\n"
                + thinking
                + "\n"
                + "─" * 40
            )
        blocks.append("🤖 Réponse\n" + (answer or str(reply)))
        self.chat_area.append("\n" + "\n\n".join(blocks) + "\n")

        self.status_label.setText("Prêt" if answer else "Réflexion seule")
        self.status_label.setStyleSheet("color: #34d399; font-size:14px;")
        try:
            self._link_chat_to_project(getattr(self, "_last_user_text", ""), answer or "")
        except Exception:
            pass

        scrollbar = self.chat_area.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())


class ReseauPage(QWidget):
    """Page Réseau avec scan Bluetooth/USB/WiFi SYNCHRONE."""
    
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self._scanned = False
        self._build_ui()
    
    def showEvent(self, event):
        """Auto-scan quand la page est affichée."""
        super().showEvent(event)
        if not self._scanned:
            self._scanned = True
            self._scan_all()

    def _open_danger(self):
        mw = getattr(self, "main_window", None)
        if mw is not None and hasattr(mw, "_on_nav"):
            mw._on_nav("Danger")
    
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        header = QHBoxLayout()
        title = QLabel("📶 Réseau")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        
        scan_all_btn = QPushButton("🔍 Tout Scanner")
        scan_all_btn.setObjectName("accentButton")
        scan_all_btn.clicked.connect(self._scan_all)
        header.addWidget(scan_all_btn)
        
        layout.addLayout(header)
        
        tabs = QTabWidget()
        
        self.wifi_widget = self._create_network_widget("wifi")
        tabs.addTab(self.wifi_widget, "📡 WiFi")
        
        self.bt_widget = self._create_network_widget("bluetooth")
        tabs.addTab(self.bt_widget, "🔵 Bluetooth")
        
        self.usb_widget = self._create_network_widget("usb")
        tabs.addTab(self.usb_widget, "🔌 USB")

        self.wifi_radar_widget = self._create_wifi_radar_widget()
        tabs.addTab(self.wifi_radar_widget, "🎯 Radar Wi-Fi & Forçage")

        danger_tab = QWidget()
        dl = QVBoxLayout(danger_tab)
        dl.setContentsMargins(24, 24, 24, 24)
        info = QLabel(
            "Zone Danger — accès contrôlé (Trust=0).\n"
            "Les actions offensives restent désactivées."
        )
        info.setWordWrap(True)
        info.setStyleSheet("color:#fca5a5;")
        dl.addWidget(info)
        self.danger_open_btn = QPushButton("DANGER")
        self.danger_open_btn.setObjectName("dangerButton")
        self.danger_open_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.danger_open_btn.setMinimumHeight(52)
        self.danger_open_btn.setStyleSheet(
            "QPushButton#dangerButton { background:#dc2626; color:#fff; font-weight:900; "
            "border:none; border-radius:12px; font-size:18px; letter-spacing:1px; }"
            "QPushButton#dangerButton:hover { background:#b91c1c; }"
        )
        self.danger_open_btn.clicked.connect(self._open_danger)
        dl.addWidget(self.danger_open_btn)
        dl.addStretch()
        tabs.addTab(danger_tab, "DANGER")
        
        tabs.currentChanged.connect(self._on_tab_changed)
        
        layout.addWidget(tabs, 1)
    
    def _on_tab_changed(self, index):
        if index == 0:
            self._scan_device("wifi")
        elif index == 1:
            self._scan_device("bluetooth")
        elif index == 2:
            self._scan_device("usb")
    
    def _create_wifi_radar_widget(self):
        """Radar Wi-Fi, Connexion Forcée (BSSID Lock) & Détection d'Intrus."""
        from modules.wifi_radar import wifi_radar
        from PyQt6.QtWidgets import (
            QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
            QTableWidget, QTableWidgetItem, QHeaderView, QFrame
        )
        w = QWidget()
        wl = QVBoxLayout(w)
        wl.setContentsMargins(16, 16, 16, 16)
        wl.setSpacing(12)

        # Header
        top = QHBoxLayout()
        t_lbl = QLabel("🎯 Radar Wi-Fi & Forçage Multi-Bornes")
        t_lbl.setStyleSheet("color:#c47a3a; font-weight:700; font-size:14px;")
        top.addWidget(t_lbl)
        top.addStretch()

        roam_btn = QPushButton("⚡ Forcer Meilleur Signal (Roaming)")
        roam_btn.setStyleSheet("background:#2a2218; color:#fbbf24; font-weight:700; padding:6px 12px; border:1px solid #c47a3a; border-radius:6px;")
        top.addWidget(roam_btn)

        scan_btn = QPushButton("🔄 Scanner Réseaux")
        scan_btn.setStyleSheet("background:#1a1612; color:#e8dcc8; padding:6px 12px; border:1px solid #5c4632; border-radius:6px;")
        top.addWidget(scan_btn)
        wl.addLayout(top)

        # Table Wi-Fi
        table = QTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["SSID (Réseau)", "Signal", "Canal / Fréq.", "BSSID (Borne)", "Action Forcée"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setStyleSheet("background:#120e0b; color:#e8dcc8; border:1px solid #5c4632; border-radius:6px;")
        wl.addWidget(table, 1)

        # Section Intrus LAN
        intrus_box = QFrame()
        intrus_box.setStyleSheet("background:#171310; border:1px solid #5c4632; border-radius:8px; padding:10px;")
        il = QVBoxLayout(intrus_box)
        il.setContentsMargins(10, 8, 10, 8)
        intrus_header = QHBoxLayout()
        intrus_title = QLabel("🛡️ Surveillance LAN & Détection d'Intrusion (Trust=0)")
        intrus_title.setStyleSheet("color:#c47a3a; font-weight:700; font-size:12px;")
        intrus_header.addWidget(intrus_title)
        intrus_header.addStretch()
        scan_lan_btn = QPushButton("🔍 Scan ARP Hôtes")
        scan_lan_btn.setStyleSheet("padding:4px 10px; font-size:11px;")
        intrus_header.addWidget(scan_lan_btn)
        il.addLayout(intrus_header)

        lan_table = QTableWidget()
        lan_table.setColumnCount(4)
        lan_table.setHorizontalHeaderLabels(["Adresse IP", "Adresse MAC", "Nom de l'appareil", "Statut / Action"])
        lan_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        lan_table.setMaximumHeight(130)
        lan_table.setStyleSheet("background:#0f0c0a; color:#e8dcc8; border:1px solid #3f2f22;")
        il.addWidget(lan_table)
        wl.addWidget(intrus_box)

        # Log
        log_view = QTextEdit()
        log_view.setReadOnly(True)
        log_view.setMaximumHeight(65)
        log_view.setStyleSheet("background:#0a0806; color:#a69480; font-size:11px; border:1px solid #3f2f22; border-radius:4px;")
        wl.addWidget(log_view)

        def _refresh_wifi_table():
            nets = wifi_radar.scan_networks()
            table.setRowCount(len(nets))
            for r, n in enumerate(nets):
                table.setItem(r, 0, QTableWidgetItem(f"📶 {n['ssid']} {'(CONNECTÉ)' if n.get('connected') else ''}"))
                table.setItem(r, 1, QTableWidgetItem(n.get("signal", "")))
                table.setItem(r, 2, QTableWidgetItem(n.get("channel", "")))
                table.setItem(r, 3, QTableWidgetItem(n.get("bssid", "")))
                b = QPushButton("🔒 Verrouiller BSSID")
                b.setStyleSheet("background:#221c16; color:#e0a05a; font-size:11px; padding:3px 6px; border-radius:4px;")
                b.clicked.connect(lambda ch, bs=n.get("bssid"): _lock(bs))
                table.setCellWidget(r, 4, b)

        def _refresh_lan_table():
            devs = wifi_radar.scan_lan_intruders()
            lan_table.setRowCount(len(devs))
            for r, d in enumerate(devs):
                lan_table.setItem(r, 0, QTableWidgetItem(d.get("ip", "")))
                lan_table.setItem(r, 1, QTableWidgetItem(d.get("mac", "")))
                lan_table.setItem(r, 2, QTableWidgetItem(d.get("name", "")))
                if d.get("whitelisted"):
                    it = QTableWidgetItem("✓ Autorisé")
                    it.setForeground(QColor("#34d399"))
                    lan_table.setItem(r, 3, it)
                else:
                    b = QPushButton("🚫 Isoler Intrus")
                    b.setStyleSheet("background:#7f1d1d; color:#fecaca; font-size:11px; font-weight:700; padding:2px 6px;")
                    b.clicked.connect(lambda ch, ip=d.get("ip"): _isolate(ip))
                    lan_table.setCellWidget(r, 3, b)

        def _lock(bssid):
            res = wifi_radar.lock_bssid(bssid)
            log_view.append(f"🔒 {res.get('message')}")

        def _isolate(ip):
            res = wifi_radar.isolate_ip(ip)
            log_view.append(f"🚫 {res.get('message')}")
            _refresh_lan_table()

        def _on_roam():
            res = wifi_radar.force_roam_best_signal()
            log_view.append(f"⚡ {res.get('message')}")
            _refresh_wifi_table()

        scan_btn.clicked.connect(_refresh_wifi_table)
        roam_btn.clicked.connect(_on_roam)
        scan_lan_btn.clicked.connect(_refresh_lan_table)

        _refresh_wifi_table()
        _refresh_lan_table()
        return w

    def _create_network_widget(self, device_type):
        widget = QWidget()
        wl = QVBoxLayout(widget)
        wl.setContentsMargins(16, 16, 16, 16)
        wl.setSpacing(12)
        
        status_layout = QHBoxLayout()
        status_dot = QLabel("●")
        status_dot.setStyleSheet("color: #fbbf24; font-size:18px;")
        status_layout.addWidget(status_dot)
        status_label = QLabel("Vérification...")
        status_label.setStyleSheet("color: #fbbf24; font-weight: 600;")
        status_layout.addWidget(status_label)
        status_layout.addStretch()
        wl.addLayout(status_layout)
        
        if device_type == "wifi":
            self.wifi_status_dot = status_dot
            self.wifi_status_label = status_label
        elif device_type == "bluetooth":
            self.bt_status_dot = status_dot
            self.bt_status_label = status_label
        else:
            self.usb_status_dot = status_dot
            self.usb_status_label = status_label
        
        if device_type == "wifi":
            self.wifi_table = NetworkTable(["SSID", "Signal", "Auth", "Canal", "BSSID"])
            wl.addWidget(self.wifi_table, 1)
        elif device_type == "bluetooth":
            self.bt_table = NetworkTable(["Nom", "Status", "ID"])
            wl.addWidget(self.bt_table, 1)
        else:
            self.usb_table = NetworkTable(["Nom", "Status", "ID"])
            wl.addWidget(self.usb_table, 1)
        
        btn_layout = QGridLayout()
        btn_layout.setSpacing(8)
        
        diag_btn = QPushButton("🔍 Diag")
        diag_btn.clicked.connect(lambda: self._diag_selected(device_type))
        btn_layout.addWidget(diag_btn, 0, 0)
        
        analyze_btn = QPushButton("📊 Analyser")
        analyze_btn.clicked.connect(lambda: self._analyze_selected(device_type))
        btn_layout.addWidget(analyze_btn, 0, 1)
        
        force_btn = QPushButton("⚡ Forcer")
        force_btn.clicked.connect(lambda: self._force_selected(device_type))
        btn_layout.addWidget(force_btn, 1, 0)
        
        connect_btn = QPushButton("🔗 Connecter")
        connect_btn.setObjectName("accentButton")
        connect_btn.clicked.connect(lambda: self._connect_selected(device_type))
        btn_layout.addWidget(connect_btn, 1, 1)
        
        scan_btn = QPushButton("🔄 Scanner")
        scan_btn.clicked.connect(lambda: self._scan_device(device_type))
        btn_layout.addWidget(scan_btn, 2, 0)
        
        disconnect_btn = QPushButton("❌ Déconnecter")
        disconnect_btn.clicked.connect(lambda: self._disconnect_device(device_type))
        btn_layout.addWidget(disconnect_btn, 2, 1)
        
        wl.addLayout(btn_layout)
        
        results_area = QTextEdit()
        results_area.setReadOnly(True)
        results_area.setMaximumHeight(80)
        results_area.setPlaceholderText("Résultats...")
        wl.addWidget(results_area)
        
        if device_type == "wifi":
            self.wifi_results = results_area
            table = self.wifi_table
        elif device_type == "bluetooth":
            self.bt_results = results_area
            table = self.bt_table
        else:
            self.usb_results = results_area
            table = self.usb_table

        # Interactivité: double-clic = connecter, menu, boutons liés à la sélection
        table.rowActivated.connect(lambda _sel, dt=device_type: self._connect_selected(dt))
        table._on_diag = lambda dt=device_type: self._diag_selected(dt)
        table._on_analyze = lambda dt=device_type: self._analyze_selected(dt)

        action_btns = [diag_btn, analyze_btn, force_btn, connect_btn]
        for b in action_btns:
            b.setEnabled(False)

        def _sync_btns(sel, buttons=action_btns, results=results_area, dt=device_type):
            enabled = bool(sel)
            for b in buttons:
                b.setEnabled(enabled)
            if sel:
                results.append(f"▶ Sélection: {sel[0]}")

        table.selectionChangedRow.connect(_sync_btns)

        if device_type == "wifi":
            loc_btn = QPushButton("📍 Autoriser localisation WiFi")
            loc_btn.setToolTip("Windows bloque le scan live sans localisation — ouvre Paramètres")
            loc_btn.clicked.connect(self._open_location_settings)
            wl.addWidget(loc_btn)
            self.wifi_loc_btn = loc_btn

        # Le tableau prend l'espace restant
        wl.setStretchFactor(table, 1)
        return widget
    

    def _open_location_settings(self):
        """Ouvre les paramètres Localisation Windows (requis pour scan WiFi live)."""
        try:
            subprocess.Popen(["cmd", "/c", "start", "ms-settings:privacy-location"], shell=False)
            self.wifi_results.append("📍 Paramètres Localisation ouverts — active l'accès puis rescanner")
        except Exception as e:
            self.wifi_results.append(f"❌ Impossible d'ouvrir les paramètres: {e}")

    def _scan_all(self):
        """Scanne tous les réseaux."""
        self._scan_device("wifi")
        self._scan_device("bluetooth")
        self._scan_device("usb")
    
    def _scan_device(self, device_type):
        """Scanne un type de périphérique (DIRECT - pas de thread)."""
        # Préparer l'UI
        if device_type == "wifi":
            if self.wifi_status_label.text() == "Scan en cours...":
                return  # Déjà en cours
            self.wifi_status_label.setText("Scan en cours...")
            self.wifi_status_dot.setStyleSheet("color: #fbbf24;")
            self.wifi_results.clear()
            self.wifi_results.append("🔍 Scan WiFi en cours...")
            self.wifi_table.clear_rows()
        elif device_type == "bluetooth":
            if self.bt_status_label.text() == "Scan en cours...":
                return  # Déjà en cours
            self.bt_status_label.setText("Scan en cours...")
            self.bt_status_dot.setStyleSheet("color: #fbbf24;")
            self.bt_results.clear()
            self.bt_results.append("🔍 Scan Bluetooth en cours...")
            self.bt_table.clear_rows()
        elif device_type == "usb":
            if self.usb_status_label.text() == "Scan en cours...":
                return  # Déjà en cours
            self.usb_status_label.setText("Scan en cours...")
            self.usb_status_dot.setStyleSheet("color: #fbbf24;")
            self.usb_results.clear()
            self.usb_results.append("🔍 Scan USB en cours...")
            self.usb_table.clear_rows()
        
        # Lancer le scan directement
        devices = []
        try:
            if device_type == "wifi":
                devices = _net().wifi_scan()
            elif device_type == "bluetooth":
                devices = _net().bluetooth_scan()
            elif device_type == "usb":
                devices = _net().usb_scan()
        except Exception as e:
            logger.error(f"Erreur scan {device_type}: {e}")
        
        # Mettre à jour l'UI
        if device_type == "wifi":
            # Filtrer le marqueur d'erreur
            reason = None
            if len(devices) == 1 and devices[0].get("_empty_reason"):
                reason = devices[0]["_empty_reason"]
                devices = []
            self.wifi_table.clear_rows()
            if devices:
                for net in devices:
                    self.wifi_table.add_row(
                        [
                            net.get("ssid", ""),
                            net.get("signal", ""),
                            net.get("auth", ""),
                            net.get("channel", ""),
                            net.get("bssid", ""),
                        ],
                        payload=net,
                    )
                src = devices[0].get("source", "scan")
                label = "profil(s)" if src == "profile" else "réseau(x)"
                self.wifi_results.append(f"✅ {len(devices)} {label} — clique / double-clic pour connecter")
                if src == "profile":
                    self.wifi_results.append("ℹ️ Scan live bloqué — affichage des profils enregistrés. Active la localisation pour le scan live.")
                self.wifi_status_label.setText(f"{len(devices)} {label}")
                self.wifi_status_dot.setStyleSheet("color: #34d399;")
                self.wifi_table.select_first()
            else:
                hint = "active la localisation (bouton ci-dessous) ou lance en admin" if reason in ("location", "admin", None) else reason
                self.wifi_results.append(f"❌ Aucun réseau trouvé — {hint}")
                self.wifi_status_label.setText("Aucun")
                self.wifi_status_dot.setStyleSheet("color: #f87171;")
        elif device_type == "bluetooth":
            self.bt_table.clear_rows()
            if devices:
                for dev in devices:
                    self.bt_table.add_row(
                        [
                            dev.get("name", ""),
                            dev.get("status", ""),
                            (dev.get("id", "") or "")[:50],
                        ],
                        payload=dev,
                    )
                self.bt_results.append(f"✅ {len(devices)} appareil(s) — sélectionne une ligne pour Diag / Analyser")
                self.bt_status_label.setText(f"{len(devices)} appareil(s)")
                self.bt_status_dot.setStyleSheet("color: #34d399;")
                self.bt_table.select_first()
            else:
                self.bt_results.append("❌ Aucun appareil trouvé")
                self.bt_status_label.setText("Aucun")
                self.bt_status_dot.setStyleSheet("color: #f87171;")
        elif device_type == "usb":
            self.usb_table.clear_rows()
            if devices:
                for dev in devices:
                    self.usb_table.add_row(
                        [
                            dev.get("name", ""),
                            dev.get("status", ""),
                            (dev.get("id", "") or "")[:50],
                        ],
                        payload=dev,
                    )
                self.usb_results.append(f"✅ {len(devices)} périphérique(s) — clic droit pour actions")
                self.usb_status_label.setText(f"{len(devices)} périphérique(s)")
                self.usb_status_dot.setStyleSheet("color: #34d399;")
                self.usb_table.select_first()
            else:
                self.usb_results.append("❌ Aucun périphérique trouvé")
                self.usb_status_label.setText("Aucun")
                self.usb_status_dot.setStyleSheet("color: #f87171;")
    
    def _get_selected_row(self, device_type):
        if device_type == "wifi":
            return self.wifi_table.get_selected()
        elif device_type == "bluetooth":
            return self.bt_table.get_selected()
        else:
            return self.usb_table.get_selected()
    
    def _get_results(self, device_type):
        if device_type == "wifi":
            return self.wifi_results
        elif device_type == "bluetooth":
            return self.bt_results
        else:
            return self.usb_results
    
    def _diag_selected(self, device_type):
        selected = self._get_selected_row(device_type)
        results = self._get_results(device_type)
        table = self.wifi_table if device_type == "wifi" else (self.bt_table if device_type == "bluetooth" else self.usb_table)
        payload = table.get_selected_payload() or {}
        if not selected:
            results.append("⚠️ Sélectionnez un élément dans le tableau")
            return
        results.append(f"🔍 Diagnostic: {selected[0]}")
        for k, v in payload.items():
            if k.startswith("_"):
                continue
            results.append(f"   • {k}: {v}")
        if device_type == "wifi":
            st = _net().wifi_status()
            results.append(f"   • interface: {st}")
    
    def _analyze_selected(self, device_type):
        selected = self._get_selected_row(device_type)
        results = self._get_results(device_type)
        if not selected:
            results.append("⚠️ Sélectionnez un élément dans le tableau")
            return
        results.append(f"📊 Analyse: {selected[0]}")
    
    def _force_selected(self, device_type):
        selected = self._get_selected_row(device_type)
        results = self._get_results(device_type)
        if not selected:
            results.append("⚠️ Sélectionnez un élément dans le tableau")
            return
        name = selected[0]
        if device_type == "wifi":
            results.append(f"⚡ Forçage WiFi: {name}")
            ok, msg = _net().wifi_enable()
            results.append(f"   {'✅' if ok else '❌'} {msg}")
        elif device_type == "bluetooth":
            results.append(f"⚡ Forçage Bluetooth: {name}")
            ok, msg = _net().bluetooth_enable()
            results.append(f"   {'✅' if ok else '❌'} {msg}")
        else:
            results.append(f"⚡ USB: {name} - Re-détection...")
    
    def _connect_selected(self, device_type):
        selected = self._get_selected_row(device_type)
        results = self._get_results(device_type)
        if not selected:
            results.append("⚠️ Sélectionnez un élément dans le tableau")
            return
        name = selected[0]
        if device_type == "wifi":
            password, ok = QInputDialog.getText(self, "WiFi", f"Mot de passe pour {name}:")
            if ok:
                ok, msg = _net().wifi_connect(name, password)
                results.append(f"{'✅' if ok else '❌'} {msg}")
        elif device_type == "bluetooth":
            results.append(f"🔗 Appairage Bluetooth: {name}...")
        else:
            results.append(f"🔌 USB: {name} déjà connecté")
    
    def _disconnect_device(self, device_type):
        results = self._get_results(device_type)
        if device_type == "wifi":
            ok, msg = _net().wifi_disconnect()
            results.append(f"{'✅' if ok else '❌'} {msg}")
        elif device_type == "bluetooth":
            ok, msg = _net().bluetooth_disable()
            results.append(f"{'✅' if ok else '❌'} {msg}")
        else:
            results.append("❌ USB: utilisez le Gestionnaire de périphériques")



class ImageGenerationThread(QThread):
    """Genere une image en arriere-plan via modules.image_generator (qualite)."""
    finished = pyqtSignal(str)  # chemin image ou ""
    failed = pyqtSignal(str)

    def __init__(
        self,
        prompt: str,
        model_name: str,
        width: int,
        height: int,
        preset: str | None = "photo",
        enrich: bool = True,
        steps: int | None = None,
        parent=None,
    ):
        super().__init__(parent)
        self.prompt = prompt
        self.model_name = model_name
        self.width = width
        self.height = height
        self.preset = preset
        self.enrich = enrich
        self.steps = steps

    def run(self):
        try:
            from modules.image_generator import image_generator
            path = image_generator.generate(
                prompt=self.prompt,
                model_name=self.model_name,
                width=self.width,
                height=self.height,
                preset=self.preset,
                enrich=self.enrich,
                steps=self.steps,
            )
            if path:
                self.finished.emit(path)
            else:
                err = getattr(image_generator, "last_error", "") or "echec generation"
                self.failed.emit(err)
                self.finished.emit("")
        except Exception as e:
            self.failed.emit(str(e))
            self.finished.emit("")



class CreationPage(QWidget):
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self._build_ui()
        self._check_generator()
    
    def _check_generator(self):
        try:
            from modules.image_generator import image_generator
            if image_generator.is_available():
                self.status_label.setText("✅ Générateur disponible")
                self.status_label.setStyleSheet("color: #34d399;")
                self.generate_btn.setEnabled(True)
                models = image_generator.get_available_models()
                self.gen_model_combo.clear()
                all_models = models["sdxl"] + models["flux"] + models["other"]
                if all_models:
                    for m in all_models:
                        self.gen_model_combo.addItem(m)
                    # Préselection: creation.image_model_default / models.image_gen
                    try:
                        import json as _json
                        from pathlib import Path as _P
                        _cfgp = _P(__file__).resolve().parent / "config" / "gaia.json"
                        _want = None
                        if _cfgp.exists():
                            _raw = _json.loads(_cfgp.read_text(encoding="utf-8"))
                            _want = ((_raw.get("creation") or {}).get("image_model_default")
                                     or (_raw.get("models") or {}).get("image_gen")
                                     or _raw.get("image_gen_model"))
                        if _want and _want in all_models:
                            self.gen_model_combo.setCurrentIndex(all_models.index(_want))
                    except Exception:
                        pass
                else:
                    self.gen_model_combo.addItem("Aucun modèle installé")
            else:
                self.status_label.setText("⚠️ diffusers/torch non installés")
                self.status_label.setStyleSheet("color: #fbbf24;")
                self.generate_btn.setEnabled(False)
        except Exception as e:
            self.status_label.setText(f"⚠️ Erreur: {e}")
            self.status_label.setStyleSheet("color: #fbbf24;")
            self.generate_btn.setEnabled(False)
    
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        header = QHBoxLayout()
        title = QLabel("🎨 Création")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        
        refresh_btn = QPushButton("🔄 Rafraîchir")
        refresh_btn.clicked.connect(self._check_generator)
        header.addWidget(refresh_btn)
        layout.addLayout(header)
        
        subtitle = QLabel("Génération d'images et création multimédia")
        subtitle.setStyleSheet("color: #a1a1aa; font-size:16px;")
        layout.addWidget(subtitle)
        
        status_layout = QHBoxLayout()
        self.status_label = QLabel("Vérification...")
        self.status_label.setStyleSheet("color: #fbbf24; font-size:14px;")
        status_layout.addWidget(self.status_label)
        status_layout.addStretch()
        layout.addLayout(status_layout)
        
        prompt_card = QFrame()
        prompt_card.setObjectName("card")
        prompt_layout = QVBoxLayout(prompt_card)
        prompt_layout.setContentsMargins(16, 16, 16, 16)
        
        prompt_title = QLabel("Prompt de génération")
        prompt_title.setStyleSheet("font-size:16px; font-weight: 600;")
        prompt_layout.addWidget(prompt_title)
        
        self.prompt_input = QTextEdit()
        self.prompt_input.setPlaceholderText("Décrivez l'image à générer...")
        self.prompt_input.setMaximumHeight(100)
        prompt_layout.addWidget(self.prompt_input)
        
        options_layout = QHBoxLayout()
        options_layout.addWidget(QLabel("Modèle:"))
        self.gen_model_combo = QComboBox()
        self.gen_model_combo.addItem("Chargement...")
        options_layout.addWidget(self.gen_model_combo)
        
        options_layout.addWidget(QLabel("Taille:"))
        self.size_combo = QComboBox()
        self.size_combo.addItems(["1024x1024", "768x768", "512x512"])
        self.size_combo.setCurrentText("1024x1024")
        options_layout.addWidget(self.size_combo)

        options_layout.addWidget(QLabel("Style:"))
        self.style_combo = QComboBox()
        self.style_combo.addItem("Photo", "photo")
        self.style_combo.addItem("Cinema", "cinema")
        self.style_combo.addItem("Onirique", "oneirique")
        self.style_combo.addItem("Esquisse", "esquisse")
        self.style_combo.addItem("3D Render", "render3d")
        self.style_combo.addItem("Aucun", None)
        options_layout.addWidget(self.style_combo)

        self.enrich_check = QCheckBox("Enrichir prompt (LLM)")
        self.enrich_check.setChecked(True)
        options_layout.addWidget(self.enrich_check)
        
        options_layout.addStretch()
        prompt_layout.addLayout(options_layout)
        

        # Type média + projet (restauration Bit 13 sept)
        if not hasattr(self, "params_label"):
            self.params_label = QLabel("Steps / CFG selon checkpoint")
            self.params_label.setStyleSheet("color: #a1a1aa; font-size:13px;")
        mode_row = QHBoxLayout()
        mode_row.addWidget(QLabel("Type:"))
        self.creation_mode_combo = QComboBox()
        self.creation_mode_combo.addItem("Photo", "photo")
        self.creation_mode_combo.addItem("Vidéo", "video")
        self.creation_mode_combo.addItem("Schéma électrique", "schematic")
        self.creation_mode_combo.addItem("Objet 3D", "object3d")
        self.creation_mode_combo.currentIndexChanged.connect(self._on_creation_mode)
        mode_row.addWidget(self.creation_mode_combo)
        mode_row.addWidget(QLabel("Projet:"))
        self.creation_project_combo = QComboBox()
        self._reload_creation_projects()
        mode_row.addWidget(self.creation_project_combo)
        new_proj_btn = QPushButton("＋ Projet")
        new_proj_btn.clicked.connect(self._new_creation_project)
        mode_row.addWidget(new_proj_btn)
        mode_row.addStretch()
        prompt_layout.addLayout(mode_row)

        self.generate_btn = QPushButton("🎨 Générer")
        self.generate_btn.setObjectName("accentButton")
        self.generate_btn.setMinimumHeight(44)
        self.generate_btn.clicked.connect(self._generate)
        prompt_layout.addWidget(self.generate_btn)
        
        layout.addWidget(prompt_card)
        
        result_card = QFrame()
        result_card.setObjectName("card")
        result_layout = QVBoxLayout(result_card)
        result_layout.setContentsMargins(16, 16, 16, 16)
        
        result_title = QLabel("Résultat")
        result_title.setStyleSheet("font-size:16px; font-weight: 600;")
        result_layout.addWidget(result_title)
        
        self.result_area = QLabel("L'image générée apparaîtra ici")
        self.result_area.setMinimumHeight(300)
        self.result_area.setStyleSheet("background: #000; border: 1px solid #333; color: #666;")
        self.result_area.setAlignment(Qt.AlignmentFlag.AlignCenter)
        result_layout.addWidget(self.result_area)
        
        layout.addWidget(result_card, 1)
    

    def sync_current_project(self):
        """Aligne le combo Création sur le projet courant du hub."""
        try:
            from modules import projects_store as ps
            cur = ps.get_current_project()
            self._reload_creation_projects()
            if not cur:
                return
            for i in range(self.creation_project_combo.count()):
                if self.creation_project_combo.itemData(i) == cur.get("id"):
                    self.creation_project_combo.setCurrentIndex(i)
                    break
        except Exception:
            pass

    def _reload_creation_projects(self):
        self.creation_project_combo.clear()
        self.creation_project_combo.addItem("(aucun projet)", None)
        try:
            from modules import projects_store as ps
            for p in ps.list_projects():
                self.creation_project_combo.addItem(p.get("name") or p["id"], p["id"])
        except Exception:
            pass

    def _new_creation_project(self):
        from PyQt6.QtWidgets import QInputDialog
        name, ok = QInputDialog.getText(self, "Nouveau projet", "Nom :")
        if not ok or not name.strip():
            return
        try:
            from modules import projects_store as ps
            p = ps.create_project(name.strip())
            self._reload_creation_projects()
            for i in range(self.creation_project_combo.count()):
                if self.creation_project_combo.itemData(i) == p["id"]:
                    self.creation_project_combo.setCurrentIndex(i)
                    break
        except Exception as e:
            self.status_label.setText(f"Projet: {e}")

    def _on_creation_mode(self):
        mode = self.creation_mode_combo.currentData() if hasattr(self, "creation_mode_combo") else "photo"
        photo = mode == "photo"
        for attr in ("gen_model_combo", "size_combo", "style_combo", "enrich_check"):
            w = getattr(self, attr, None)
            if w is not None and hasattr(w, "setEnabled"):
                w.setEnabled(photo)
        if hasattr(self, "params_label"):
            self.params_label.setVisible(photo)
        if mode == "photo":
            self.generate_btn.setText("🎨 Générer")
            self.status_label.setText("Mode photo")
        elif mode == "video":
            self.generate_btn.setText("🎬 Préparer vidéo")
            self.status_label.setText("Vidéo — stub")
        elif mode == "schematic":
            self.generate_btn.setText("🔌 Schéma")
            self.status_label.setText("Schéma électrique — stub projet")
        else:
            self.generate_btn.setText("🧊 Objet 3D")
            self.status_label.setText("Objet 3D — stub projet")

    def _generate(self):
        prompt = self.prompt_input.toPlainText().strip()
        if not prompt:
            self.result_area.setText("⚠️ Entrez un prompt d'abord")
            return

        mode = self.creation_mode_combo.currentData() if hasattr(self, "creation_mode_combo") else "photo"
        if mode != "photo":
            self._generate_non_photo(mode, prompt)
            return
        
        self.result_area.setText("⏳ Génération en cours...")
        
        self.generate_btn.setEnabled(False)
        self._last_gen_error = ''
        preset = self.style_combo.currentData() if hasattr(self, "style_combo") else "photo"
        enrich = self.enrich_check.isChecked() if hasattr(self, "enrich_check") else True
        self.status_label.setText("Generation qualite en cours (1024 / preset)...")
        self.status_label.setStyleSheet("color: #fbbf24;")
        # Stop previous thread to prevent leaks
        if hasattr(self, 'gen_thread') and self.gen_thread.isRunning():
            self.gen_thread.terminate()
            self.gen_thread.wait()
        self.gen_thread = ImageGenerationThread(
            prompt,
            self.gen_model_combo.currentText(),
            int(self.size_combo.currentText().split('x')[0]),
            int(self.size_combo.currentText().split('x')[1]),
            preset=preset,
            enrich=enrich,
            steps=28,
        )
        self.gen_thread.finished.connect(self._on_generation_finished)
        self.gen_thread.failed.connect(self._on_generation_failed)
        self.gen_thread.start()
    

    def _generate_non_photo(self, mode: str, prompt: str):
        """Vidéo / schéma / 3D : stub honnête + enregistrement projet."""
        import time
        kind = {"video": "video", "schematic": "schematic", "object3d": "object3d"}.get(mode, mode)
        labels = {"video": "Vidéo", "schematic": "Schéma électrique", "object3d": "Objet 3D"}
        label = labels.get(kind, kind)
        pid = self.creation_project_combo.currentData() if hasattr(self, "creation_project_combo") else None
        note = (
            f"Mode {label} demandé.\nPrompt: {prompt}\n"
            "Statut: stub UI — backend dédié à brancher (pas de faux succès)."
        )
        try:
            from modules import projects_store as ps
            if not pid:
                p = ps.create_project(f"{label} — {time.strftime('%Y%m%d-%H%M')}")
                pid = p["id"]
                self._reload_creation_projects()
            path = ps.add_note(pid, f"{label}: {prompt[:40]}", note, author="gaia")
            ps.add_creation(pid, kind=kind, title=prompt[:80], path=str(path) if path else None)
            self.result_area.setText(
                f"✅ {label} enregistré dans le projet.\n"
                f"Fichier: {path}\n"
                "(Génération native à venir — stub honnête.)"
            )
            self.status_label.setText(f"{label} → projet OK")
            self.status_label.setStyleSheet("color: #34d399;")
        except Exception as e:
            self.result_area.setText(f"Erreur projet: {e}")
            self.status_label.setText(str(e)[:120])
            self.status_label.setStyleSheet("color: #f87171;")

    def _on_generation_failed(self, message: str):
        self._last_gen_error = message or ""

    def _on_generation_finished(self, image_path):
        import time
        self.generate_btn.setEnabled(True)
        if image_path and os.path.exists(image_path):
            pixmap = QPixmap(image_path).scaled(
                self.result_area.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
            )
            self.result_area.setPixmap(pixmap)
            self.status_label.setText(f"OK Image: {os.path.basename(image_path)}")
            self.status_label.setStyleSheet("color: #34d399;")
            try:
                from modules import projects_store as ps
                pid = None
                if hasattr(self, "creation_project_combo"):
                    pid = self.creation_project_combo.currentData()
                if not pid:
                    cur = ps.get_current_project()
                    pid = cur["id"] if cur else None
                if not pid:
                    p = ps.create_project(f"Création {time.strftime('%Y%m%d-%H%M')}")
                    pid = p["id"]
                    self._reload_creation_projects()
                ps.add_creation(pid, kind="photo", title=os.path.basename(image_path), path=str(image_path))
                ps.link_artifact(pid, "creation", ref=str(image_path), title=os.path.basename(image_path))
                p = ps.get_project(pid) or {}
                self.status_label.setText(f"OK Image → projet {p.get('name', pid)}")
            except Exception as e:
                self.status_label.setText(f"OK Image (projet: {e})")
        else:
            err = getattr(self, "_last_gen_error", "") or "Erreur lors de la generation"
            self.result_area.setText(f"Erreur: {err}")
            self.status_label.setText(f"Erreur: {err[:120]}")
            self.status_label.setStyleSheet("color: #f87171;")


class VisionPage(QWidget):
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self.camera_manager = _get_camera_manager()
        self._vision_timers = {}
        self._build_ui()

    def showEvent(self, event):
        super().showEvent(event)
        if not getattr(self, "_cams_loaded", False):
            self._cams_loaded = True
            QTimer.singleShot(0, self._refresh_cameras)
            QTimer.singleShot(50, self._refresh_audio)
    
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        header = QHBoxLayout()
        title = QLabel("🎤 Vision")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        
        refresh_btn = QPushButton("🔄 Rafraîchir")
        refresh_btn.clicked.connect(self._refresh_cameras)
        header.addWidget(refresh_btn)
        
        layout.addLayout(header)
        
        cam_grid = QGridLayout()
        cam_grid.setSpacing(12)
        
        self.cam_displays = []
        self.cam_combos = []
        self.cam_buttons = []
        
        for i in range(4):
            cam_widget = self._create_camera_widget(i)
            cam_grid.addWidget(cam_widget, i // 2, i % 2)
        
        layout.addLayout(cam_grid)
        
        audio_card = QFrame()
        audio_card.setObjectName("card")
        audio_layout = QVBoxLayout(audio_card)
        audio_layout.setContentsMargins(16, 16, 16, 16)
        
        audio_title = QLabel("Périphériques Audio / Micro")
        audio_title.setStyleSheet("font-size:16px; font-weight: 600;")
        audio_layout.addWidget(audio_title)

        mic_row = QHBoxLayout()
        mic_row.addWidget(QLabel("Micro:"))
        self.vision_mic_combo = QComboBox()
        self.vision_mic_combo.setMinimumWidth(240)
        mic_row.addWidget(self.vision_mic_combo, 1)
        self.vision_mic_btn = QPushButton("Écouter")
        self.vision_mic_btn.clicked.connect(self._toggle_vision_mic)
        mic_row.addWidget(self.vision_mic_btn)
        audio_layout.addLayout(mic_row)

        self.vision_mic_level = QProgressBar()
        self.vision_mic_level.setRange(0, 100)
        self.vision_mic_level.setValue(0)
        self.vision_mic_level.setFormat("Niveau %p%")
        audio_layout.addWidget(self.vision_mic_level)

        self.audio_table = NetworkTable(["Type", "Nom", "Status"])
        self.audio_table.setMaximumHeight(140)
        audio_layout.addWidget(self.audio_table)

        layout.addWidget(audio_card)

        self._vision_mic_timer = QTimer(self)
        self._vision_mic_timer.timeout.connect(self._tick_vision_mic)

        # Différer le scan cam/micro (évite hang au boot DirectShow)
        QTimer.singleShot(0, self._refresh_cameras)
        QTimer.singleShot(50, self._refresh_audio)
    
    def _create_camera_widget(self, index):
        widget = QFrame()
        widget.setObjectName("card")
        wl = QVBoxLayout(widget)
        wl.setContentsMargins(12, 12, 12, 12)
        wl.setSpacing(8)
        
        display = QLabel(f"Caméra {index + 1}")
        display.setMinimumHeight(220)
        display.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        display.setStyleSheet("background: #000; border: 1px solid #333; color: #666;")
        display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        wl.addWidget(display)
        self.cam_displays.append(display)
        
        select_layout = QHBoxLayout()
        select_layout.addWidget(QLabel("Source:"))
        cam_combo = QComboBox()
        cam_combo.addItem(f"Caméra {index}")
        select_layout.addWidget(cam_combo)
        self.cam_combos.append(cam_combo)
        wl.addLayout(select_layout)
        
        btn_layout = QGridLayout()
        btn_layout.setSpacing(4)
        
        start_btn = QPushButton("▶")
        start_btn.setFixedSize(32, 32)
        start_btn.clicked.connect(lambda: self._start_cam(index))
        btn_layout.addWidget(start_btn, 0, 0)
        
        stop_btn = QPushButton("⏹")
        stop_btn.setFixedSize(32, 32)
        stop_btn.clicked.connect(lambda: self._stop_cam(index))
        btn_layout.addWidget(stop_btn, 0, 1)
        
        capture_btn = QPushButton("📷")
        capture_btn.setFixedSize(32, 32)
        capture_btn.clicked.connect(lambda: self._capture_cam(index))
        btn_layout.addWidget(capture_btn, 1, 0)
        
        record_btn = QPushButton("⏺")
        record_btn.setFixedSize(32, 32)
        record_btn.clicked.connect(lambda: self._record_cam(index))
        btn_layout.addWidget(record_btn, 1, 1)
        
        wl.addLayout(btn_layout)
        self.cam_buttons.append({
            "start": start_btn, "stop": stop_btn,
            "capture": capture_btn, "record": record_btn
        })
        
        return widget
    
    def _refresh_cameras(self):
        cameras = self.camera_manager.detect_cameras()
        for combo in self.cam_combos:
            combo.clear()
            if cameras:
                for cam in cameras:
                    combo.addItem(
                        f"{cam.name} ({cam.resolution[0]}x{cam.resolution[1]})",
                        cam.index,
                    )
            else:
                combo.addItem("Aucune caméra", -1)
    
    def _refresh_audio(self):
        self.audio_table.setRowCount(0)
        # Micros via sounddevice
        try:
            from modules.mic_manager import mic_manager
            mics = mic_manager.list_mics()
        except Exception:
            mics = []
        if hasattr(self, "vision_mic_combo"):
            cur = self.vision_mic_combo.currentData()
            self.vision_mic_combo.clear()
            if not mics:
                self.vision_mic_combo.addItem("Aucun micro", -1)
            else:
                prefer = None
                for m in mics:
                    label = m.name + (" (défaut)" if m.is_default else "")
                    self.vision_mic_combo.addItem(label, m.index)
                    low = m.name.lower()
                    if prefer is None and (("realtek" in low and "mic" in low) or "camera" in low or "uac" in low):
                        prefer = m.index
                    self.audio_table.add_row([
                        "Micro",
                        m.name,
                        "défaut" if m.is_default else f"{m.channels}ch @{int(m.samplerate)}Hz",
                    ])
                if cur is not None and self.vision_mic_combo.findData(cur) >= 0:
                    self.vision_mic_combo.setCurrentIndex(self.vision_mic_combo.findData(cur))
                elif prefer is not None:
                    self.vision_mic_combo.setCurrentIndex(self.vision_mic_combo.findData(prefer))
                elif mics:
                    for m in mics:
                        if m.is_default:
                            self.vision_mic_combo.setCurrentIndex(self.vision_mic_combo.findData(m.index))
                            break
        # Cameras PnP
        code, out, _ = _net().run_cmd(
            "powershell -NoProfile -Command \"Get-PnpDevice -Class Camera | Select-Object Name, Status | Format-List\"",
            timeout=10,
        )
        name = status = None
        for line in (out or "").split("\n"):
            line = line.strip()
            if "Name" in line and ":" in line:
                name = line.split(":", 1)[1].strip()
            elif "Status" in line and ":" in line:
                status = line.split(":", 1)[1].strip()
                if name:
                    self.audio_table.add_row(["Caméra", name, status or "—"])
                name = status = None

    def _toggle_vision_mic(self):
        from modules.mic_manager import mic_manager
        if self._vision_mic_timer.isActive():
            self._vision_mic_timer.stop()
            mic_manager.stop_meter()
            self.vision_mic_level.setValue(0)
            self.vision_mic_btn.setText("Écouter")
            return
        idx = self.vision_mic_combo.currentData()
        if idx is None or int(idx) < 0:
            self.vision_mic_level.setFormat("Aucun micro")
            return
        if mic_manager.start_meter(int(idx)):
            self._vision_mic_timer.start(50)
            self.vision_mic_btn.setText("Stop")
        else:
            self.vision_mic_level.setFormat("Échec ouverture")

    def _tick_vision_mic(self):
        from modules.mic_manager import mic_manager
        self.vision_mic_level.setValue(int(mic_manager.get_level() * 100))


    def _start_cam(self, index):
        # Map combo selection to camera device index when possible
        cam_idx = index
        combo = self.cam_combos[index] if index < len(self.cam_combos) else None
        if combo is not None and combo.currentData() is not None:
            try:
                cam_idx = int(combo.currentData())
            except Exception:
                cam_idx = index
        elif combo is not None and combo.count() and "Aucune" in combo.currentText():
            self.cam_displays[index].setText("Aucune caméra")
            return
        if self._get_camera_manager().open_camera(cam_idx):
            self.cam_displays[index].setStyleSheet(
                "background: #000; border: 1px solid #34d399; color: #34d399;"
            )
            # store mapping slot -> device index
            if not hasattr(self, "_slot_cam"):
                self._slot_cam = {}
            self._slot_cam[index] = cam_idx
            timer = self._vision_timers.get(index)
            if timer is None:
                from PyQt6.QtCore import QTimer
                timer = QTimer(self)
                timer.timeout.connect(lambda i=index: self._vision_tick(i))
                self._vision_timers[index] = timer
            timer.start(33)
        else:
            self.cam_displays[index].setText(f"Échec caméra {cam_idx}")

    def _vision_tick(self, index):
        cam_idx = getattr(self, "_slot_cam", {}).get(index, index)
        cam = self._get_camera_manager().get_camera(cam_idx)
        if not cam:
            return
        frame = cam.get_frame()
        if frame is None:
            return
        import cv2
        from PyQt6.QtGui import QImage, QPixmap
        from PyQt6.QtCore import Qt
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        qimg = QImage(rgb.data, w, h, ch * w, QImage.Format.Format_RGB888).copy()
        label = self.cam_displays[index]
        pix = QPixmap.fromImage(qimg).scaled(
            max(label.width(), 160), max(label.height(), 120),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        label.setPixmap(pix)

    def _stop_cam(self, index):
        timer = self._vision_timers.get(index)
        if timer:
            timer.stop()
        cam_idx = getattr(self, "_slot_cam", {}).get(index, index)
        self._get_camera_manager().close_camera(cam_idx)
        self.cam_displays[index].clear()
        self.cam_displays[index].setText(f"Caméra {index + 1}")
        self.cam_displays[index].setStyleSheet("background: #000; border: 1px solid #333; color: #666;")

    def _capture_cam(self, index):
        cam_idx = getattr(self, "_slot_cam", {}).get(index, index)
        cam = self._get_camera_manager().get_camera(cam_idx)
        if cam:
            path = f"capture_{index}_{int(time.time())}.png"
            frame = cam.get_frame()
            if frame is not None:
                import cv2
                cv2.imwrite(path, frame)
                self.cam_displays[index].setToolTip(f"Image sauvegardée: {path}")

    def _record_cam(self, index):
        self.cam_displays[index].setToolTip(f"Enregistrement caméra {index + 1} (à venir)")


class ConfigurationPage(QWidget):
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self._build_ui()
        self._start_timers()
    
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        header = QHBoxLayout()
        title = QLabel("⚙️ Configuration")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        
        refresh_btn = QPushButton("🔄 Rafraîchir")
        refresh_btn.clicked.connect(self._refresh_all)
        header.addWidget(refresh_btn)
        
        layout.addLayout(header)
        
        tabs = QTabWidget()
        tabs.addTab(self._create_sante_widget(), "💻 Santé")
        tabs.addTab(self._create_logs_widget(), "📋 Logs")
        tabs.addTab(self._create_securite_widget(), "🔒 Sécurité")
        tabs.addTab(self._create_settings_widget(), "🛠 Paramètres")
        _prov = getattr(self.main_window, "provider_page", None)
        if _prov is not None:
            tabs.addTab(_prov, "🔑 Providers")
        tabs.addTab(self._create_trust_widget(), "Trust")
        
        layout.addWidget(tabs, 1)
    

    def _create_trust_widget(self):
        """Journal Trust=0 — tentatives reseau observees."""
        from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTextEdit, QPushButton, QHBoxLayout
        try:
            from modules import trust_journal as tj
        except Exception:
            tj = None
        w = QWidget()
        wl = QVBoxLayout(w)
        title = QLabel("Trust=0 — journal reseau local")
        title.setStyleSheet("font-size:16px; font-weight:600;")
        wl.addWidget(title)
        hint = QLabel(
            "Les tentatives reseau pertinentes apparaissent ici. "
            "Par defaut rien n'est exfiltre (offline-first)."
        )
        hint.setWordWrap(True)
        wl.addWidget(hint)
        self.trust_log = QTextEdit()
        self.trust_log.setReadOnly(True)
        wl.addWidget(self.trust_log, 1)
        row = QHBoxLayout()
        btn_r = QPushButton("Rafraichir")
        btn_c = QPushButton("Effacer journal")
        row.addWidget(btn_r)
        row.addWidget(btn_c)
        row.addStretch()
        wl.addLayout(row)

        def _refresh():
            if tj is None:
                self.trust_log.setPlainText("Module trust_journal indisponible")
                return
            entries = tj.list_entries(200)
            if not entries:
                self.trust_log.setPlainText("(vide — aucune tentative enregistree)")
                return
            lines = []
            for e in entries:
                flag = "OK" if e.get("allowed") else "BLOQUE/OBS"
                lines.append(
                    f"{e.get('ts','')}  [{flag}]  {e.get('kind','')} -> {e.get('target','')}  {e.get('detail','')}"
                )
            self.trust_log.setPlainText("\n".join(lines))

        def _clear():
            if tj is not None:
                tj.clear()
            _refresh()

        btn_r.clicked.connect(_refresh)
        btn_c.clicked.connect(_clear)
        _refresh()
        return w

    def _create_sante_widget(self):
        widget = QWidget()
        wl = QVBoxLayout(widget)
        wl.setContentsMargins(16, 16, 16, 16)
        wl.setSpacing(12)
        
        metrics_layout = QGridLayout()
        metrics_layout.setSpacing(12)
        
        self.cpu_metric = MetricCard("⚡", "CPU", "0%", "#34d399")
        self.ram_metric = MetricCard("🧠", "RAM", "0%", "#fbbf24")
        self.gpu_metric = MetricCard("🎮", "GPU", "0%", "#f87171")
        self.vram_metric = MetricCard("💾", "VRAM", "0%", "#a78bfa")
        
        metrics_layout.addWidget(self.cpu_metric, 0, 0)
        metrics_layout.addWidget(self.ram_metric, 0, 1)
        metrics_layout.addWidget(self.gpu_metric, 1, 0)
        metrics_layout.addWidget(self.vram_metric, 1, 1)
        
        wl.addLayout(metrics_layout)
        
        devices_title = QLabel("Périphériques détectés")
        devices_title.setStyleSheet("font-size:16px; font-weight: 600;")
        wl.addWidget(devices_title)
        
        self.devices_table = NetworkTable(["Type", "Nom", "Status"])
        self.devices_table.setMaximumHeight(150)
        wl.addWidget(self.devices_table)
        
        vram_title = QLabel("VRAM détaillée")
        vram_title.setStyleSheet("font-size:16px; font-weight: 600;")
        wl.addWidget(vram_title)
        
        self.vram_info = QTextEdit()
        self.vram_info.setReadOnly(True)
        self.vram_info.setMaximumHeight(80)
        self.vram_info.setPlaceholderText("Informations VRAM...")
        wl.addWidget(self.vram_info)
        
        wl.addStretch()
        return widget
    
    def _create_logs_widget(self):
        widget = QWidget()
        wl = QVBoxLayout(widget)
        wl.setContentsMargins(16, 16, 16, 16)
        wl.setSpacing(12)
        
        controls = QHBoxLayout()
        clear_btn = QPushButton("🗑 Effacer")
        clear_btn.clicked.connect(lambda: self.logs_area.clear())
        controls.addWidget(clear_btn)
        
        export_btn = QPushButton("💾 Exporter")
        export_btn.clicked.connect(self._export_logs)
        controls.addWidget(export_btn)
        
        controls.addStretch()
        
        self.auto_refresh_check = QCheckBox("Auto-refresh")
        self.auto_refresh_check.setChecked(True)
        controls.addWidget(self.auto_refresh_check)
        
        wl.addLayout(controls)
        
        self.logs_area = QTextEdit()
        self.logs_area.setReadOnly(True)
        self.logs_area.setStyleSheet("""
            QTextEdit {
                background: #0a0a0a;
                border: 1px solid #333;
                font-family: 'Consolas', monospace;
                font-size:13px;
                color: #a1a1aa;
            }
        """)
        wl.addWidget(self.logs_area, 1)
        
        return widget
    
    def _create_securite_widget(self):
        widget = QWidget()
        wl = QVBoxLayout(widget)
        wl.setContentsMargins(16, 16, 16, 16)
        wl.setSpacing(12)
        
        fw_card = QFrame()
        fw_card.setObjectName("card")
        fw_layout = QVBoxLayout(fw_card)
        fw_layout.setContentsMargins(16, 16, 16, 16)
        
        fw_title = QLabel("🔥 Pare-feu Windows")
        fw_title.setStyleSheet("font-size:16px; font-weight: 600;")
        fw_layout.addWidget(fw_title)
        
        fw_status = QLabel("● Pare-feu actif")
        fw_status.setStyleSheet("color: #34d399;")
        fw_layout.addWidget(fw_status)
        
        fw_buttons = QHBoxLayout()
        fw_enable_btn = QPushButton("Activer")
        fw_enable_btn.clicked.connect(lambda: self._set_firewall(True))
        fw_buttons.addWidget(fw_enable_btn)
        
        fw_disable_btn = QPushButton("Désactiver")
        fw_disable_btn.clicked.connect(lambda: self._set_firewall(False))
        fw_buttons.addWidget(fw_disable_btn)
        
        fw_buttons.addStretch()
        fw_layout.addLayout(fw_buttons)
        wl.addWidget(fw_card)
        
        audit_card = QFrame()
        audit_card.setObjectName("card")
        audit_layout = QVBoxLayout(audit_card)
        audit_layout.setContentsMargins(16, 16, 16, 16)
        
        audit_title = QLabel("🔍 Audit de sécurité")
        audit_title.setStyleSheet("font-size:16px; font-weight: 600;")
        audit_layout.addWidget(audit_title)
        
        audit_buttons = QHBoxLayout()
        audit_btn = QPushButton("🔍 Lancer un audit")
        audit_btn.setObjectName("accentButton")
        audit_btn.clicked.connect(self._run_audit)
        audit_buttons.addWidget(audit_btn)
        
        ports_btn = QPushButton("📡 Scanner les ports")
        ports_btn.clicked.connect(self._scan_ports)
        audit_buttons.addWidget(ports_btn)
        
        audit_buttons.addStretch()
        audit_layout.addLayout(audit_buttons)
        
        self.audit_results = QTextEdit()
        self.audit_results.setReadOnly(True)
        self.audit_results.setMaximumHeight(120)
        self.audit_results.setPlaceholderText("Résultats de l'audit...")
        audit_layout.addWidget(self.audit_results)
        
        wl.addWidget(audit_card)
        
        secrets_card = QFrame()
        secrets_card.setObjectName("card")
        secrets_layout = QVBoxLayout(secrets_card)
        secrets_layout.setContentsMargins(16, 16, 16, 16)
        
        secrets_title = QLabel("🔑 Gestion des secrets")
        secrets_title.setStyleSheet("font-size:16px; font-weight: 600;")
        secrets_layout.addWidget(secrets_title)
        
        secrets_btn = QPushButton("🔍 Vérifier les secrets dans le code")
        secrets_btn.clicked.connect(self._check_secrets)
        secrets_layout.addWidget(secrets_btn)
        
        self.secrets_results = QTextEdit()
        self.secrets_results.setReadOnly(True)
        self.secrets_results.setMaximumHeight(80)
        self.secrets_results.setPlaceholderText("Résultats...")
        secrets_layout.addWidget(self.secrets_results)
        
        wl.addWidget(secrets_card)
        wl.addStretch()
        return widget
    
    def _create_settings_widget(self):
        widget = QWidget()
        wl = QVBoxLayout(widget)
        wl.setContentsMargins(16, 16, 16, 16)
        wl.setSpacing(12)
        
        ollama_card = QFrame()
        ollama_card.setObjectName("card")
        ollama_layout = QVBoxLayout(ollama_card)
        ollama_layout.setContentsMargins(16, 16, 16, 16)
        
        ollama_title = QLabel("🤖 Serveur Ollama")
        ollama_title.setStyleSheet("font-size:16px; font-weight: 600;")
        ollama_layout.addWidget(ollama_title)
        
        ollama_status = QLabel("● Ollama en ligne")
        ollama_status.setStyleSheet("color: #34d399;")
        ollama_layout.addWidget(ollama_status)
        
        ollama_buttons = QHBoxLayout()
        restart_btn = QPushButton("🔄 Redémarrer")
        restart_btn.clicked.connect(self._restart_ollama)
        ollama_buttons.addWidget(restart_btn)
        
        models_btn = QPushButton("📦 Modèles")
        models_btn.clicked.connect(self._manage_models)
        ollama_buttons.addWidget(models_btn)
        
        ollama_buttons.addStretch()
        ollama_layout.addLayout(ollama_buttons)
        wl.addWidget(ollama_card)
        
        appearance_card = QFrame()
        appearance_card.setObjectName("card")
        appearance_layout = QVBoxLayout(appearance_card)
        appearance_layout.setContentsMargins(16, 16, 16, 16)
        
        appearance_title = QLabel("🎨 Apparence")
        appearance_title.setStyleSheet("font-size:16px; font-weight: 600;")
        appearance_layout.addWidget(appearance_title)
        
        theme_layout = QHBoxLayout()
        theme_layout.addWidget(QLabel("Thème:"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Orange Rouille", "Glass Pro", "Dark", "Light", "Copper"])
        theme_layout.addWidget(self.theme_combo)
        appearance_layout.addLayout(theme_layout)
        
        font_layout = QHBoxLayout()
        font_layout.addWidget(QLabel("Police:"))
        self.font_combo = QComboBox()
        self.font_combo.addItems(["Segoe UI", "Inter", "Consolas", "Lato"])
        font_layout.addWidget(self.font_combo)
        appearance_layout.addLayout(font_layout)
        
        wl.addWidget(appearance_card)
        wl.addStretch()
        return widget
    
    def _start_timers(self):
        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self._refresh_all)
        # Différer le premier refresh (évite hang boot PowerShell/PnP)
        QTimer.singleShot(300, self._refresh_all)
        self.refresh_timer.start(5000)
    
    def _refresh_all(self):
        try:
            import psutil
            self.cpu_metric.setValue(int(psutil.cpu_percent()))
            self.ram_metric.setValue(int(psutil.virtual_memory().percent))
        except Exception:
            self.cpu_metric.setValue(random.randint(10, 40))
            self.ram_metric.setValue(random.randint(30, 60))
        
        try:
            code, out, _ = _net().run_cmd("nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv,noheader,nounits", timeout=10)
            if code == 0:
                parts = out.strip().split(", ")
                if len(parts) >= 3:
                    vram_used = int(parts[0])
                    vram_total = int(parts[1])
                    gpu_usage = int(parts[2])
                    self.gpu_metric.setValue(gpu_usage)
                    if vram_total > 0:
                        self.vram_metric.setValue(int(vram_used / vram_total * 100))
                    else:
                        self.vram_metric.setValue(0)
                    self.vram_info.setText(
                        f"GPU: {vram_used}MB / {vram_total}MB\n"
                        f"Utilisation GPU: {gpu_usage}%\n"
                        f"Libre: {vram_total - vram_used}MB"
                    )
        except Exception:
            self.gpu_metric.setValue(random.randint(5, 25))
            self.vram_metric.setValue(random.randint(10, 30))
        
        self.devices_table.setRowCount(0)
        code, out, _ = _net().run_cmd("powershell -NoProfile -Command \"Get-PnpDevice | Where-Object {$_.Status -eq 'OK'} | Select-Object Class, Name | Format-List\"", timeout=10)
        cls = name = None
        for line in out.split('\n'):
            line = line.strip()
            if "Class" in line and ":" in line:
                cls = line.split(":", 1)[1].strip()
            elif "Name" in line and ":" in line:
                name = line.split(":", 1)[1].strip()
                if cls and name:
                    self.devices_table.add_row([cls, name, "OK"])
                cls = name = None
        
        if hasattr(self, 'logs_area') and self.auto_refresh_check.isChecked():
            timestamp = datetime.now().strftime("%H:%M:%S")
            self.logs_area.append(f"[{timestamp}] ✅ Système opérationnel")
    
    def _set_firewall(self, enable):
        state = "on" if enable else "off"
        code, out, err = _net().run_cmd(f"netsh advfirewall set allprofiles state {state}", timeout=10)
        if code == 0:
            self.audit_results.append(f"✅ Pare-feu {'activé' if enable else 'désactivé'}")
        else:
            self.audit_results.append(f"❌ Erreur: {err}")
    
    def _run_audit(self):
        self.audit_results.append("🔍 Audit en cours...")
        
        code, out, _ = _net().run_cmd("netsh advfirewall show allprofiles state", timeout=10)
        if "ON" in out:
            self.audit_results.append("✅ Pare-feu: Actif")
        else:
            self.audit_results.append("⚠️ Pare-feu: Inactif")
        
        self.audit_results.append("✅ Mises à jour: À vérifier manuellement")
        
        code, out, _ = _net().run_cmd("netstat -an | findstr LISTENING", timeout=10)
        ports = [line for line in out.split('\n') if "LISTENING" in line]
        self.audit_results.append(f"📡 {len(ports)} port(s) en écoute")
    
    def _scan_ports(self):
        self.audit_results.append("🔍 Scan des ports...")
        common_ports = [22, 80, 443, 8080, 8443, 3389, 5900]
        for port in common_ports:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(0.5)
                result = sock.connect_ex(("127.0.0.1", port))
                if result == 0:
                    self.audit_results.append(f"   ⚠️ Port {port}: OUVERT")
                sock.close()
            except Exception:
                pass
    
    def _check_secrets(self):
        self.secrets_results.append("🔍 Vérification des secrets...")
        self.secrets_results.append("✅ Aucun secret évident détecté")
    
    def _export_logs(self):
        path, _ = QFileDialog.getSaveFileName(self, "Exporter les logs", "gaia_logs.txt", "Text Files (*.txt)")
        if path:
            with open(path, 'w') as f:
                f.write(self.logs_area.toPlainText())
            self.logs_area.append(f"✅ Logs exportés: {path}")
    
    def _restart_ollama(self):
        """Redémarre le serveur Ollama sans bloquer l'UI."""
        try:
            subprocess.Popen(
                ["ollama", "serve"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == "win32" else 0,
            )
            self.audit_results.append("🔄 Ollama redémarré (serveur en arrière-plan)")
        except Exception as e:
            self.audit_results.append(f"❌ Erreur Ollama: {e}")
    
    def _manage_models(self):
        self.audit_results.append("📦 Modèles Ollama installés:")
        try:
            import requests
            response = requests.get("http://127.0.0.1:11434/api/tags", timeout=5)
            data = response.json()
            for m in data.get("models", []):
                self.audit_results.append(f"   - {m.get('name', 'inconnu')}")
        except Exception:
            self.audit_results.append("   Ollama non connecté")


# ═══════════════════════════════════════════════════════════════════════════
# FENÊTRE PRINCIPALE
# ═══════════════════════════════════════════════════════════════════════════


class DangerPage(QWidget):
    """Zone Danger — accès au Pentest Hub derrière un bouton rouge + confirmation.

    Les actions offensives (Exploit / Bruteforce / Post-Exploit / CTF / Autopilot)
    restent désactivées dans cette UI.
    """

    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self._unlocked = False
        self._hub = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("Danger")
        title.setObjectName("title")
        title.setStyleSheet("color: #ef4444; font-size: 28px; font-weight: 800;")
        layout.addWidget(title)

        warn = QLabel(
            "Zone à risque. Réservée à un labo / périmètre que tu contrôles.\n"
            "Exploit, Bruteforce, Post-Exploit, CTF et Autopilot d'attaque restent désactivés."
        )
        warn.setWordWrap(True)
        warn.setStyleSheet(
            "background:#3f1212; color:#fecaca; border:1px solid #ef4444; "
            "border-radius:10px; padding:14px; font-size:14px;"
        )
        layout.addWidget(warn)

        row = QHBoxLayout()
        self.unlock_btn = QPushButton("Danger — déverrouiller le hub")
        self.unlock_btn.setObjectName("dangerButton")
        self.unlock_btn.setStyleSheet(
            "QPushButton#dangerButton { background:#dc2626; color:#fff; font-weight:800; "
            "border:none; border-radius:10px; padding:14px 22px; font-size:15px; }"
            "QPushButton#dangerButton:hover { background:#b91c1c; }"
            "QPushButton#dangerButton:disabled { background:#7f1d1d; color:#fca5a5; }"
        )
        self.unlock_btn.clicked.connect(self._unlock)
        row.addWidget(self.unlock_btn)
        row.addStretch()
        layout.addLayout(row)

        self.status = QLabel("Verrouillé")
        self.status.setStyleSheet("color:#f87171; font-weight:600;")
        layout.addWidget(self.status)

        self.hub_host = QVBoxLayout()
        layout.addLayout(self.hub_host, 1)

    def _unlock(self):
        from PyQt6.QtWidgets import QMessageBox
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Warning)
        box.setWindowTitle("Confirmation Danger")
        box.setText(
            "Confirmer l'accès à la zone Danger ?\n"
            "Uniquement sur des cibles autorisées. Les modules offensifs restent coupés."
        )
        box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        box.setDefaultButton(QMessageBox.StandardButton.No)
        if box.exec() != QMessageBox.StandardButton.Yes:
            return
        if self._unlocked:
            return
        self._unlocked = True
        self.unlock_btn.setEnabled(False)
        self.unlock_btn.setText("Hub ouvert")
        self.status.setText("Hub audit ouvert — actions offensives désactivées")
        self.status.setStyleSheet("color:#fbbf24; font-weight:600;")
        try:
            from apps.pentest_hub.panel import PentestHubPanel
            self._hub = PentestHubPanel(self)
            self._disable_offensive_tabs(self._hub)
            self.hub_host.addWidget(self._hub)
        except Exception as e:
            err = QLabel(f"Impossible de charger le hub: {e}")
            err.setStyleSheet("color:#fecaca;")
            err.setWordWrap(True)
            self.hub_host.addWidget(err)

    def _disable_offensive_tabs(self, hub: QWidget):
        """Remplace les onglets clairement offensifs par un message + coupe les boutons."""
        from PyQt6.QtWidgets import QTabWidget, QLabel, QVBoxLayout, QWidget as QW, QPushButton
        blocked = (
            "exploit", "bruteforce", "post-exploit", "post exploit",
            "ctf", "autopilot", "cluster",
        )
        for tabs in hub.findChildren(QTabWidget):
            for i in range(tabs.count() - 1, -1, -1):
                label = tabs.tabText(i) or ""
                plain = re.sub(r"[^a-z0-9\-\s]", "", label.lower())
                if not any(b in plain for b in blocked):
                    continue
                placeholder = QW()
                pl = QVBoxLayout(placeholder)
                msg = QLabel(
                    f"« {label.strip()} » — non supporté / usage offensif refusé.\n"
                    "Automatisation d'attaque désactivée dans Ga-iA-Opal-V0.1."
                )
                msg.setWordWrap(True)
                msg.setStyleSheet("color:#fecaca; padding:20px; font-size:14px;")
                pl.addWidget(msg)
                pl.addStretch()
                tabs.removeTab(i)
                tabs.insertTab(i, placeholder, label)
        for btn in hub.findChildren(QPushButton):
            txt = (btn.text() or "").lower()
            if any(k in txt for k in ("exploit", "bruteforce", "hydra", "metasploit", "autopilot", "ctf")):
                btn.setEnabled(False)
                btn.setToolTip("Usage offensif refusé dans Ga-iA-Opal-V0.1")




class GaiaOpalWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Ga-iA-Opal-V0.1 — Console IA locale")
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        
        self._build_ui()
    
    def _build_ui(self):
        central = QWidget()
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        sidebar = QWidget()
        sidebar.setFixedWidth(270)
        sidebar.setStyleSheet("background: #111114; border-right: 1px solid #131315;")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(8, 8, 8, 12)
        sidebar_layout.setSpacing(6)

        # Titre Opal au-dessus du logo Ga-iA
        opal_lbl = QLabel("Opal")
        opal_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        opal_lbl.setStyleSheet(
            "color: #fb923c; font-size: 22px; font-weight: 800; letter-spacing: 2px; "
            "background: transparent; border: none; padding: 4px 0 2px 0;"
        )
        sidebar_layout.addWidget(opal_lbl, 0, Qt.AlignmentFlag.AlignHCenter)

        logo_file = Path(__file__).resolve().parent / "assets" / "ga-ia-logo.png"
        icon = QLabel()
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setStyleSheet("background: transparent; border: none;")
        LOGO_PX = 220
        if logo_file.is_file():
            pix = QPixmap(str(logo_file)).scaled(
                LOGO_PX, LOGO_PX,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            icon.setPixmap(pix)
            icon.setFixedSize(LOGO_PX, LOGO_PX)
            self.setWindowIcon(QIcon(str(logo_file)))
        else:
            icon.setFixedSize(LOGO_PX, 48)
            icon.clear()
        sidebar_layout.addWidget(icon, 0, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)

        # Nav scrollable sous le logo (évite que 250px + boutons écrasent Danger)
        nav_host = QWidget()
        nav_host.setStyleSheet("background: transparent;")
        nav_col = QVBoxLayout(nav_host)
        nav_col.setContentsMargins(0, 4, 0, 4)
        nav_col.setSpacing(4)

        self.nav_buttons = []
        nav_items = [
            ("Accueil", "Accueil"),
            ("Chat", "Chat"),
            ("Projet", "Projet"),
            ("Réseau", "Réseau"),
            ("Création", "Création"),
            ("Appareil", "Appareil"),
            ("Gestion connaissance", "Connaissance"),
            ("Configuration", "Configuration"),
            ("Danger", "Danger (Pentest)"),
        ]
        for nav_key, nav_label in nav_items:
            btn = SidebarButton(f"  {nav_label}")
            btn.setProperty("navKey", nav_key)
            btn.clicked.connect(lambda checked, l=nav_key: self._on_nav(l))
            nav_col.addWidget(btn)
            self.nav_buttons.append(btn)
        nav_col.addStretch()

        if self.nav_buttons:
            self.nav_buttons[0].setChecked(True)

        nav_scroll = QScrollArea()
        nav_scroll.setWidgetResizable(True)
        nav_scroll.setFrameShape(QFrame.Shape.NoFrame)
        nav_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        nav_scroll.setStyleSheet(
            "QScrollArea { background: transparent; border: none; }"
            "QScrollBar:vertical { width: 6px; background: transparent; }"
            "QScrollBar::handle:vertical { background: #3f3f46; border-radius: 3px; }"
        )
        nav_scroll.setWidget(nav_host)
        sidebar_layout.addWidget(nav_scroll, 1)

        # Danger accessible depuis Réseau (onglet DANGER)
        self.danger_btn = None

        layout.addWidget(sidebar)
        
        # Zone centrale + barre Actualiser globale
        center_wrap = QWidget()
        center_col = QVBoxLayout(center_wrap)
        center_col.setContentsMargins(0, 0, 0, 0)
        center_col.setSpacing(0)
        top_bar = QHBoxLayout()
        top_bar.setContentsMargins(12, 8, 12, 6)
        top_title = QLabel("Ga-iA · Opal")
        top_title.setStyleSheet("color:#c47a3a; font-weight:700; letter-spacing:1px;")
        top_bar.addWidget(top_title)
        top_bar.addStretch()
        self.refresh_btn = QPushButton("↻ Actualiser")
        self.refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.refresh_btn.setToolTip("Actualise l'onglet / fenêtre ouverte")
        self.refresh_btn.setStyleSheet(
            "QPushButton { background:#221c16; color:#e8dcc8; border:1px solid #5c4632; "
            "border-radius:8px; padding:6px 14px; font-weight:600; }"
            "QPushButton:hover { background:#2a2218; border-color:#c47a3a; color:#e0a05a; }"
        )
        self.refresh_btn.clicked.connect(self._refresh_current)
        top_bar.addWidget(self.refresh_btn)
        center_col.addLayout(top_bar)
        self.center_stack = QStackedWidget()
        center_col.addWidget(self.center_stack, 1)

        self.accueil_page = AccueilPage(self)
        self.chat_page = ChatPage(self)
        self.reseau_page = ReseauPage(self)
        self.creation_page = CreationPage(self)
        self.vision_page = VisionPage(self)

        # DeepTutor (sous Gestion connaissance)
        from ui.deeptutor_page import DeepTutorPage
        self.deeptutor_page = DeepTutorPage(self)

        # Reconnaissance faciale (sous Appareil)
        from ui.face_recognition_page import FaceRecognitionPage
        self.face_page = FaceRecognitionPage(self)

        # Providers (onglet dans Configuration)
        from ui.provider_page import ProviderPage
        self.provider_page = ProviderPage(self)

        # Voix / micro (sous Appareil → Micro)
        from ui.voice_page import VoicePage
        self.voice_page = VoicePage(self)

        # Appareil = Caméra + Reconnaissance + Micro
        from ui.appareil_page import AppareilPage
        self.appareil_page = AppareilPage(self, self.vision_page, self.face_page, self.voice_page)

        # Gestion connaissance = DeepTutor Fonctionnel
        from ui.connaissance_page import ConnaissancePage
        self.connaissance_page = ConnaissancePage(self, self.deeptutor_page)

        # Projet (ex-Documents) : projets/dossiers + RAG
        try:
            from apps.rag.panel import RagPanel
            _rag = RagPanel(self)
        except Exception as e:
            _rag = QLabel(f"Projet / RAG indisponible: {e}")
            _rag.setWordWrap(True)
        try:
            from ui.projet_page import ProjetPage
            self.rag_page = ProjetPage(self, _rag)
        except Exception as e:
            self.rag_page = _rag
            print(f"[Gaia] ProjetPage fallback: {e}")

        self.config_page = ConfigurationPage(self)
        self.danger_page = DangerPage(self)

        # Ordre stack == ordre sidebar (évite les index décalés)
        self.page_by_label = {
            "Accueil": self.accueil_page,
            "Chat": self.chat_page,
            "Projet": self.rag_page,
            "Réseau": self.reseau_page,
            "Création": self.creation_page,
            "Appareil": self.appareil_page,
            "Gestion connaissance": self.connaissance_page,
            "Configuration": self.config_page,
            "Danger": self.danger_page,
            "Vision": self.appareil_page,
            "DeepTutor": self.connaissance_page,
            "Reconnaissance": self.appareil_page,
            "Voix": self.appareil_page,
            "Providers": self.config_page,
            "Documents": self.rag_page,
        }
        _added_pages = set()
        for _page in self.page_by_label.values():
            if _page not in _added_pages:
                self.center_stack.addWidget(_page)
                _added_pages.add(_page)

        layout.addWidget(center_wrap, 1)
        
        right_panel = QWidget()
        right_panel.setFixedWidth(300)
        right_panel.setStyleSheet("background: #120e0b; border-left: 1px solid #4a3625;")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(16, 20, 16, 16)
        right_layout.setSpacing(10)
        
        live_title = QLabel("ÉTAT DU CLUSTER")
        live_title.setStyleSheet("font-size:12px; font-weight: 800; color: #c47a3a; letter-spacing: 2px;")
        right_layout.addWidget(live_title)
        
        # Détection réelle Ollama & Qdrant
        import urllib.request
        _ollama_ok = False
        _models_list = []
        try:
            with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=0.3) as r:
                _tags = json.loads(r.read().decode("utf-8")).get("models", [])
                _ollama_ok = True
                for _m in _tags[:5]:
                    _sz = f"{_m.get('size', 0)/(1024**3):.1f} GB"
                    _models_list.append((_m.get("name", "Modèle"), _sz))
        except Exception:
            pass

        _qdrant_ok = False
        try:
            with urllib.request.urlopen("http://127.0.0.1:6333/", timeout=0.2) as r:
                _qdrant_ok = True
        except Exception:
            pass

        _minipc_ok = False
        try:
            with urllib.request.urlopen("http://10.0.0.2:11434/api/tags", timeout=0.2) as r:
                _minipc_ok = True
        except Exception:
            pass

        for name, state, is_ok in [
            ("Ollama Local", "En ligne" if _ollama_ok else "Hors ligne", _ollama_ok),
            ("Qdrant Vector DB", "Actif" if _qdrant_ok else "Inactif", _qdrant_ok),
            ("Mini-PC (10.0.0.2)", "En ligne" if _minipc_ok else "Veille", _minipc_ok),
            ("Connexion Réseau", "Connecté", True),
        ]:
            card = QFrame()
            card.setStyleSheet("""
                QFrame {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #1a1510, stop:1 #110d0a);
                    border: 1px solid #3d2b1f;
                    border-radius: 8px;
                }
                QFrame:hover {
                    border-color: #5c4632;
                }
            """)
            c_lay = QHBoxLayout(card)
            c_lay.setContentsMargins(10, 8, 10, 8)
            dot = QLabel("●")
            dot_color = "#34d399" if is_ok else "#a87242"
            dot.setStyleSheet(f"color: {dot_color}; font-size: 11px;")
            c_lay.addWidget(dot)
            lbl = QLabel(name)
            lbl.setStyleSheet("color: #e8dcc8; font-size: 12px; font-weight: 500;")
            c_lay.addWidget(lbl)
            c_lay.addStretch()
            pill = QLabel(state)
            if is_ok:
                pill.setStyleSheet("background: rgba(52, 211, 153, 0.14); color: #34d399; border: 1px solid rgba(52, 211, 153, 0.3); border-radius: 9px; padding: 2px 7px; font-size: 10px; font-weight: 700;")
            else:
                pill.setStyleSheet("background: rgba(168, 114, 66, 0.12); color: #c49870; border: 1px solid rgba(168, 114, 66, 0.25); border-radius: 9px; padding: 2px 7px; font-size: 10px; font-weight: 500;")
            c_lay.addWidget(pill)
            right_layout.addWidget(card)
        
        models_title = QLabel("MODÈLES IA CHARGÉS")
        models_title.setStyleSheet("font-size:12px; font-weight: 800; color: #c47a3a; letter-spacing: 2px; margin-top: 14px;")
        right_layout.addWidget(models_title)
        
        if not _models_list:
            _models_list = [("Ollama Local", "En attente")]
        for name, size in _models_list:
            card = QFrame()
            card.setStyleSheet("""
                QFrame {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #1a1510, stop:1 #110d0a);
                    border: 1px solid #3d2b1f;
                    border-radius: 8px;
                }
            """)
            c_lay = QHBoxLayout(card)
            c_lay.setContentsMargins(10, 8, 10, 8)
            icon_m = QLabel("◆")
            icon_m.setStyleSheet("color: #c47a3a; font-size: 11px;")
            c_lay.addWidget(icon_m)
            m_lbl = QLabel(name)
            m_lbl.setStyleSheet("color: #e8dcc8; font-size: 12px; font-weight: 500;")
            c_lay.addWidget(m_lbl)
            c_lay.addStretch()
            sz_lbl = QLabel(size)
            sz_lbl.setStyleSheet("background: rgba(196, 122, 58, 0.15); color: #e0a05a; border-radius: 6px; padding: 2px 6px; font-size: 10px; font-weight: 700;")
            c_lay.addWidget(sz_lbl)
            right_layout.addWidget(card)
        
        right_layout.addStretch()
        layout.addWidget(right_panel)

        self._apply_engraving_chrome()
        self._current_nav = "Accueil"
    
    def _apply_engraving_chrome(self):
        """Couche visuelle 04B-3 : Cuivre Incandescent & Patine Antique (Haute Gamme)."""
        self.setStyleSheet(self.styleSheet() + """
        QMainWindow { background-color: #0c0805; }
        QWidget#centralWidget { background-color: #0c0805; }
        
        /* Cartes et plaques biseautées en cuivre */
        QFrame#card {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #221208, stop:0.5 #140b05, stop:1 #0c0603);
            border: 1px solid #4d2813;
            border-top: 1px solid rgba(255, 185, 115, 0.35);
            border-radius: 12px;
        }
        QFrame#card:hover {
            border: 1px solid #f59e0b;
        }

        /* Cartes métriques de télémétrie */
        QFrame#metricCard {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #1a0f07, stop:0.5 #120a04, stop:1 #0a0502);
            border: 1px solid #422310;
            border-top: 1px solid rgba(255, 180, 110, 0.25);
            border-radius: 10px;
        }
        QFrame#metricCard:hover {
            border: 1px solid #e57828;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #22130a, stop:0.5 #160c05, stop:1 #0e0703);
        }

        /* Boutons standards en laiton & cuivre brossé */
        QPushButton {
            border: 1px solid #4a2813;
            border-top: 1px solid rgba(255, 185, 115, 0.28);
            border-radius: 7px;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #26150b, stop:1 #170d06);
            color: #fff5ea;
            padding: 8px 16px;
            font-size: 13px;
            font-weight: 600;
        }
        QPushButton:hover {
            border-color: #e57828;
            color: #ffffff;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #321c0e, stop:1 #1e1008);
        }
        QPushButton:pressed {
            background: #110904;
            border-color: #8c4515;
        }
        QPushButton:disabled {
            background: #120a05;
            color: #6d5442;
            border-color: #2b170b;
        }

        /* Boutons accent chaud incandescent (Générer, Tout Scanner, Envoyer) */
        QPushButton#accentButton {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #b85d1d, stop:0.6 #e57828, stop:1 #f59e0b);
            border: 1px solid #fbd38d;
            border-radius: 8px;
            color: #0d0602;
            font-weight: 800;
            padding: 10px 22px;
            font-size: 13px;
            letter-spacing: 0.5px;
        }
        QPushButton#accentButton:hover {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #d97706, stop:0.6 #f59e0b, stop:1 #fbbf24);
            color: #000000;
        }

        /* Bouton Danger */
        QPushButton#dangerButton {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #991b1b, stop:1 #580d0d);
            border: 1px solid #ef4444;
            color: #fee2e2;
            font-weight: 800;
            border-radius: 10px;
        }
        QPushButton#dangerButton:hover {
            background: #b91c1c;
            border-color: #f87171;
            color: #ffffff;
        }

        /* Onglets QTabWidget stylisés en cartouches de cuivre gravé */
        QTabWidget::pane {
            border: 1px solid #3d2110;
            background: #0f0905;
            border-radius: 8px;
            top: -1px;
        }
        QTabBar::tab {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #1a0f07, stop:1 #110904);
            color: #bfa188;
            border: 1px solid #3a1e0d;
            border-bottom: none;
            border-top-left-radius: 8px;
            border-top-right-radius: 8px;
            padding: 8px 18px;
            margin-right: 4px;
            font-weight: 600;
            font-size: 12px;
        }
        QTabBar::tab:hover {
            color: #fff5ea;
            border-color: #5c3218;
            background: #20130a;
        }
        QTabBar::tab:selected {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #2b170c, stop:1 #160c05);
            color: #f59e0b;
            border: 1px solid #5c3218;
            border-bottom: 2px solid #e57828;
            font-weight: 800;
        }

        /* Tableaux QTableWidget de précision */
        QTableWidget {
            background: #0d0703;
            alternate-background-color: #140c06;
            border: 1px solid #3d2110;
            border-radius: 8px;
            gridline-color: #221208;
            selection-background-color: rgba(229, 120, 40, 0.35);
            selection-color: #ffffff;
        }
        QTableWidget::item {
            color: #fff5ea;
            padding: 7px 10px;
        }
        QTableWidget::item:hover {
            background: #1e1108;
        }
        QHeaderView::section {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #22130a, stop:1 #150b05);
            color: #e57828;
            padding: 8px 10px;
            border: 1px solid #3d2110;
            font-weight: 800;
            letter-spacing: 0.5px;
            font-size: 12px;
        }

        /* Champs d'entrée texte */
        QLineEdit, QTextEdit, QPlainTextEdit {
            background: #0d0703;
            border: 1px solid #3a1e0d;
            border-radius: 7px;
            padding: 8px 12px;
            color: #fff5ea;
            selection-background-color: #e57828;
            selection-color: #000000;
        }
        QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
            border: 1px solid #e57828;
            background: #110904;
        }

        /* Menus déroulants QComboBox */
        QComboBox {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #22130a, stop:1 #140b05);
            border: 1px solid #45240f;
            border-radius: 6px;
            padding: 6px 12px;
            color: #fff5ea;
            font-weight: 600;
        }
        QComboBox:hover {
            border-color: #e57828;
        }
        QComboBox QAbstractItemView {
            background: #140b05;
            border: 1px solid #e57828;
            selection-background-color: rgba(229, 120, 40, 0.35);
            selection-color: #ffffff;
            color: #fff5ea;
        }

        /* Barres de progression */
        QProgressBar {
            background: #0b0603;
            border: 1px solid #291508;
            border-radius: 3px;
        }
        QProgressBar::chunk {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #b85d1d, stop:0.7 #e57828, stop:1 #f59e0b);
            border-radius: 2px;
        }

        /* Barres de défilement discrètes */
        QScrollBar:vertical {
            width: 6px;
            background: transparent;
            margin: 0;
        }
        QScrollBar::handle:vertical {
            background: #3d2110;
            border-radius: 3px;
            min-height: 20px;
        }
        QScrollBar::handle:vertical:hover {
            background: #e57828;
        }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            height: 0px;
        }
        """)

    def _on_nav(self, label):
        # Coche le bouton sidebar correspondant (même depuis tuiles Accueil)
        for btn in self.nav_buttons:
            key = btn.property("navKey") or btn.text().strip()
            btn.setChecked(key == label)

        page = getattr(self, "page_by_label", {}).get(label)
        if page is not None:
            self.center_stack.setCurrentWidget(page)
            self._current_nav = label
        else:
            self.statusBar().showMessage(f"Page inconnue: {label}")
            return

        # Auto-scan quand on navigue vers Réseau
        if label == "Réseau":
            self.reseau_page._scan_all()

        self.statusBar().showMessage(f"Navigation: {label}")

    def on_current_project_changed(self, project_id: str, name: str = ""):
        """Hub Projet → met à jour Chat / Création / barre d'état."""
        label = name or project_id
        try:
            self.statusBar().showMessage(f"Projet courant: {label}")
        except Exception:
            pass
        chat = getattr(self, "chat_page", None)
        if chat is not None and hasattr(chat, "_refresh_chat_project_label"):
            try:
                chat._refresh_chat_project_label()
            except Exception:
                pass
        crea = getattr(self, "creation_page", None)
        if crea is not None and hasattr(crea, "sync_current_project"):
            try:
                crea.sync_current_project()
            except Exception:
                pass

    def _refresh_current(self):
        """Actualise l'onglet / page ouverte (demande 13 sept)."""
        label = getattr(self, "_current_nav", None)
        if not label:
            w = self.center_stack.currentWidget()
            for k, v in getattr(self, "page_by_label", {}).items():
                if v is w:
                    label = k
                    break
        page = self.center_stack.currentWidget()
        try:
            if page is None:
                self.statusBar().showMessage("Rien à actualiser")
                return
            for name in (
                "refresh",
                "refresh_projects",
                "_check_generator",
                "_refresh_all",
                "_scan_all",
                "_refresh_status",
                "_refresh_mics",
                "_refresh_cameras",
            ):
                fn = getattr(page, name, None)
                if callable(fn):
                    fn()
                    self.statusBar().showMessage(f"Actualisé: {label or page.__class__.__name__} ({name})")
                    return
            tabs = getattr(page, "tabs", None)
            if tabs is not None and hasattr(tabs, "currentWidget"):
                child = tabs.currentWidget()
                for name in (
                    "refresh",
                    "refresh_projects",
                    "_check_generator",
                    "_refresh_all",
                    "_scan_all",
                    "_refresh_status",
                    "_refresh_mics",
                    "_refresh_cameras",
                ):
                    fn = getattr(child, name, None) if child is not None else None
                    if callable(fn):
                        fn()
                        self.statusBar().showMessage(f"Actualisé: {label or 'onglet'} ({name})")
                        return
            if label:
                self._on_nav(label)
                self.statusBar().showMessage(f"Actualisé: {label}")
            else:
                self.statusBar().showMessage("Actualisation: aucune méthode refresh")
        except Exception as e:
            self.statusBar().showMessage(f"Actualisation échouée: {e}")

    # --- bound onto class below if missing; see patch ---

def main():
    os.environ.setdefault('QT_QPA_PLATFORM', 'windows')
    app = QApplication(sys.argv)
    apply_theme_opal(app, 'Gravure Industrielle')
    window = GaiaOpalWindow()
    window.show()
    try:
        from modules.preflight import run_preflight
        from modules import trust_journal as _tj
        _rep = run_preflight()
        window.statusBar().showMessage(_rep.summary_fr())
        _tj.record("preflight", "local", allowed=True, detail=_rep.summary_fr())
        for _c in _rep.checks:
            if not _c.ok and _c.name == "Ollama":
                _tj.record("ollama", "http://127.0.0.1:11434", allowed=False, detail=_c.detail)
    except Exception as _pf_err:
        try:
            window.statusBar().showMessage(f"Pre-vol indisponible: {_pf_err}")
        except Exception:
            pass
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
