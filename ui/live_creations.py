"""live_creations.py — Panneau latéral « Live Créations » (feed d'images en temps réel).

Affiche les créations (images générées, preuves, médias) dans un feed scrollable
qui se met à jour automatiquement :
  - écoute le bus global core.creations_bus (émission immédiate depuis un module)
  - poll un dossier de sortie (GEN_DIR = <GAIA_BASE>/memory/generations) toutes les 1.5s
    pour capter les fichiers générés par des modules qui n'émettent pas encore le signal.

Offline / Trust=0 : aucune action réseau, simple lecture de fichiers locaux.
"""
from __future__ import annotations

import os
import time
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QPixmap, QImage
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

try:
    import gaia_common as gc
    _MEMORY = Path(gc.GAIA_BASE) / "memory"
except Exception:
    _MEMORY = Path("D:/Gaia/memory")

DEFAULT_WATCH = [_MEMORY / "generations", _MEMORY / "creations", _MEMORY / "dreams"]


class LiveCreations(QFrame):
    """Panneau feed live des créations (images, preuves, médias)."""

    WIDTH = 280

    def __init__(self, parent=None, watch_dirs=None):
        super().__init__(parent)
        self.setObjectName("live_creations")
        self._seen = set()  # chemins déjà affichés
        self._watch_dirs = [Path(d) for d in (watch_dirs or DEFAULT_WATCH)]
        for d in self._watch_dirs:
            try:
                d.mkdir(parents=True, exist_ok=True)
            except Exception:
                pass
        self._build_ui()
        # Connexion au bus global (émissions immédiates depuis les modules)
        try:
            from core.creations_bus import signal as _bus_signal
            _bus_signal().creation_added.connect(self._on_creation)
        except Exception:
            pass
        # Poll live (capture les fichiers générés sans émission de signal)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._poll)
        self._timer.start(1500)
        QTimer.singleShot(300, self._poll)

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(6)

        top = QHBoxLayout()
        self.title = QLabel("Live Créations")
        self.title.setObjectName("title")
        self.title.setStyleSheet("font-weight:600; font-size:12px;")
        top.addWidget(self.title)
        top.addStretch()
        self.count = QLabel("0")
        self.count.setObjectName("muted")
        top.addWidget(self.count)
        root.addLayout(top)

        self.feed = QListWidget()
        self.feed.setObjectName("live_feed")
        self.feed.setSpacing(4)
        self.feed.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        root.addWidget(self.feed, 1)

        btn_row = QHBoxLayout()
        self.btn_clear = QPushButton("Effacer")
        self.btn_clear.setToolTip("Vide le feed (pas les fichiers)")
        self.btn_clear.clicked.connect(self.clear)
        btn_row.addWidget(self.btn_clear)
        root.addLayout(btn_row)

        self.status = QLabel("En attente de créations…")
        self.status.setObjectName("muted")
        self.status.setWordWrap(True)
        root.addWidget(self.status)

    # --- réception d'une création (bus ou poll) ---
    def _on_creation(self, path: str, kind: str = "image"):
        self._add(path, kind)

    def _poll(self):
        for d in self._watch_dirs:
            if not d.exists():
                continue
            try:
                files = sorted(d.glob("*"), key=lambda p: p.stat().st_mtime, reverse=True)
            except Exception:
                continue
            # on ajoute les plus récents d'abord, jusqu'à 12 par scan
            for f in files[:12]:
                if f.is_file() and self._is_media(f):
                    self._add(str(f), self._kind_of(f))

    def _is_media(self, f: Path) -> bool:
        return f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".mp4", ".txt", ".md")

    def _kind_of(self, f: Path) -> str:
        ext = f.suffix.lower()
        if ext in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"):
            return "image"
        if ext in (".mp4",):
            return "video"
        return "text"

    def _add(self, path: str, kind: str = "image"):
        if path in self._seen:
            return
        self._seen.add(path)
        item = QListWidgetItem(self.feed)
        widget = self._make_card(path, kind)
        item.setSizeHint(widget.sizeHint())
        self.feed.addItem(item)
        self.feed.setItemWidget(item, widget)
        self.feed.scrollToBottom()
        self.count.setText(str(self.feed.count()))
        self.status.setText(f"{kind} ajouté")

    def _make_card(self, path: str, kind: str) -> QWidget:
        card = QFrame()
        card.setObjectName("live_card")
        v = QVBoxLayout(card)
        v.setContentsMargins(4, 4, 4, 4)
        v.setSpacing(2)
        name = QLabel(Path(path).name)
        name.setObjectName("muted")
        name.setWordWrap(True)
        v.addWidget(name)
        if kind == "image":
            lbl = QLabel()
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            pix = self._load_thumb(path)
            if pix is not None:
                lbl.setPixmap(pix)
            else:
                lbl.setText("(aperçu indisponible)")
            v.addWidget(lbl)
        else:
            prev = QLabel(Path(path).read_text(encoding="utf-8", errors="replace")[:160] or "(vide)")
            prev.setObjectName("muted")
            prev.setWordWrap(True)
            v.addWidget(prev)
        card.setToolTip(path)
        return card

    def _load_thumb(self, path: str):
        try:
            img = QImage(path)
            if img.isNull():
                return None
            pix = QPixmap.fromImage(img)
            return pix.scaled(248, 248, Qt.AspectRatioMode.KeepAspectRatio,
                              Qt.TransformationMode.SmoothTransformation)
        except Exception:
            return None

    def clear(self):
        self._seen.clear()
        self.feed.clear()
        self.count.setText("0")
        self.status.setText("Feed vidé")
