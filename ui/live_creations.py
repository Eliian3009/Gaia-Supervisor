"""live_creations.py — Panneau latéral « Live Créations » (feed d'images en temps réel).

Affiche les créations (images générées, preuves, médias, modèles 3D) dans un feed
scrollable mis à jour automatiquement :
  - écoute le bus global core.creations_bus (émission immédiate depuis un module)
  - poll un dossier de sortie (GEN_DIR = <GAIA_BASE>/memory/generations) toutes les 1.5s
    pour capter les fichiers générés par des modules qui n'émettent pas encore le signal.

Fonctions :
  - filtres par type (Tous / Images / 3D / Preuves)
  - clic sur une carte -> viewer plein écran (image) ou ouverture du fichier (3D/texte)
  - compteur par type, bouton Effacer

Offline / Trust=0 : aucune action réseau, simple lecture de fichiers locaux.
"""
from __future__ import annotations

import os
import time
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QPixmap, QImage, QColor
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
    QWidget,
    QDialog,
)

try:
    import gaia_common as gc
    _MEMORY = Path(gc.GAIA_BASE) / "memory"
except Exception:
    _MEMORY = Path(os.environ.get("GAIA_BASE")
                   or (Path(os.environ.get("SystemDrive", "C:")) / "Gaia")) / "memory"

DEFAULT_WATCH = [_MEMORY / "generations", _MEMORY / "creations", _MEMORY / "dreams"]

_KIND_LABEL = {"image": "Images", "3d": "3D", "text": "Preuves"}


class _Viewer(QDialog):
    """Visionneuse plein écran d'une création (image ou texte)."""

    def __init__(self, path: str, kind: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle(Path(path).name)
        self.setMinimumSize(640, 480)
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        if kind == "image":
            lbl = QLabel()
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            pix = QPixmap(path)
            if not pix.isNull():
                lbl.setPixmap(pix.scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio,
                                          Qt.TransformationMode.SmoothTransformation))
            else:
                lbl.setText("(aperçu indisponible)")
            root.addWidget(lbl)
        else:
            from PyQt6.QtWidgets import QTextEdit
            te = QTextEdit()
            te.setReadOnly(True)
            try:
                te.setPlainText(Path(path).read_text(encoding="utf-8", errors="replace"))
            except Exception:
                te.setPlainText("(lecture impossible)")
            root.addWidget(te)
        close = QPushButton("Fermer")
        close.setToolTip("Fermer la visionneuse")
        close.clicked.connect(self.accept)
        root.addWidget(close)

    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        lbl = self.findChild(QLabel)
        if lbl is not None and not lbl.pixmap().isNull():
            lbl.setPixmap(lbl.pixmap().scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio,
                                              Qt.TransformationMode.SmoothTransformation))


class LiveCreations(QFrame):
    """Panneau feed live des créations (images, preuves, médias, 3D)."""

    WIDTH = 280

    def __init__(self, parent=None, watch_dirs=None):
        super().__init__(parent)
        self.setObjectName("live_creations")
        self._seen = set()
        self._items = []  # (path, kind) pour filtrage
        self._filter = "all"
        self._watch_dirs = [Path(d) for d in (watch_dirs or DEFAULT_WATCH)]
        for d in self._watch_dirs:
            try:
                d.mkdir(parents=True, exist_ok=True)
            except Exception:
                pass
        self._build_ui()
        try:
            from core.creations_bus import signal as _bus_signal
            _bus_signal().creation_added.connect(self._on_creation)
        except Exception:
            pass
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

        # Filtres par type
        filt = QHBoxLayout()
        self._filt_btns = {}
        for key, label in (("all", "Tous"), ("image", "Images"), ("3d", "3D"), ("text", "Preuves")):
            b = QPushButton(label)
            b.setCheckable(True)
            b.setToolTip(f"Filtrer les créations : {label}")
            b.clicked.connect(lambda _c, k=key: self._set_filter(k))
            self._filt_btns[key] = b
            filt.addWidget(b)
        self._filt_btns["all"].setChecked(True)
        root.addLayout(filt)

        self.feed = QListWidget()
        self.feed.setObjectName("live_feed")
        self.feed.setSpacing(4)
        self.feed.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.feed.itemDoubleClicked.connect(self._open_selected)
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

    # --- filtres ---
    def _set_filter(self, key: str):
        self._filter = key
        for k, b in self._filt_btns.items():
            b.setChecked(k == key)
        self._apply_filter()

    def _passes(self, kind: str) -> bool:
        if self._filter == "all":
            return True
        if self._filter == "image" and kind == "image":
            return True
        if self._filter == "3d" and kind == "3d":
            return True
        if self._filter == "text" and kind in ("text", "proof"):
            return True
        return False

    def _apply_filter(self):
        for i in range(self.feed.count()):
            item = self.feed.item(i)
            w = self.feed.itemWidget(item)
            if w is None:
                continue
            item.setHidden(not self._passes(getattr(w, "_kind", "image")))

    # --- réception ---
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
            for f in files[:12]:
                if f.is_file() and self._is_media(f):
                    self._add(str(f), self._kind_of(f))

    def _is_media(self, f: Path) -> bool:
        return f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".mp4",
                                     ".txt", ".md", ".stl", ".glb", ".obj")

    def _kind_of(self, f: Path) -> str:
        ext = f.suffix.lower()
        if ext in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"):
            return "image"
        if ext in (".mp4",):
            return "video"
        if ext in (".stl", ".glb", ".obj"):
            return "3d"
        return "text"

    def _add(self, path: str, kind: str = "image"):
        if path in self._seen:
            return
        self._seen.add(path)
        self._items.append((path, kind))
        item = QListWidgetItem(self.feed)
        widget = self._make_card(path, kind)
        item.setSizeHint(widget.sizeHint())
        self.feed.addItem(item)
        self.feed.setItemWidget(item, widget)
        self.feed.scrollToBottom()
        self._apply_filter()
        self._update_count()
        self.status.setText(f"{_KIND_LABEL.get(kind, kind)} ajouté")

    def _make_card(self, path: str, kind: str) -> QWidget:
        card = QFrame()
        card.setObjectName("live_card")
        card._kind = kind
        card._path = path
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
        elif kind == "3d":
            prev = QLabel(f"Modèle 3D ({Path(path).suffix}) — double-clic pour ouvrir")
            prev.setObjectName("muted")
            prev.setWordWrap(True)
            v.addWidget(prev)
        else:
            prev = QLabel(Path(path).read_text(encoding="utf-8", errors="replace")[:160] or "(vide)")
            prev.setObjectName("muted")
            prev.setWordWrap(True)
            v.addWidget(prev)
        card.setToolTip(f"{path}\n(double-clic pour agrandir)")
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

    # --- ouverture / viewer ---
    def _open_selected(self, item):
        w = self.feed.itemWidget(item)
        if w is None:
            return
        path, kind = getattr(w, "_path", ""), getattr(w, "_kind", "image")
        if not path or not Path(path).exists():
            return
        if kind == "image":
            _Viewer(path, "image", self).exec()
        elif kind in ("3d", "text"):
            _Viewer(path, kind, self).exec()
        else:
            try:
                os.startfile(path)
            except Exception:
                pass

    def _update_count(self):
        self.count.setText(str(self.feed.count()))

    def clear(self):
        self._seen.clear()
        self._items.clear()
        self.feed.clear()
        self._update_count()
        self.status.setText("Feed vidé")
