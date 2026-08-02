"""ui/panels/image_gen.py - Panneau Générateur d'image (SD local, 100% offline).

Prompt libre -> modules/image_gen.generate() -> PNG -> affichage + liste.
Thread-safe (QTimer.singleShot) et stylé via themes.py (objectName).
"""
import threading

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QScrollArea, QFrame
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPixmap

from ui.themes import get_t
from ui.panels.base import PanelBase


class ImageGenPanel(PanelBase):
    """Génère des images via Stable Diffusion local (diffusers, Trust=0)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._images = []
        self._build_ui()

    def _build_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(8)

        # En-tête
        t = get_t()
        title = QLabel("🎨 Générateur d'image")
        title.setObjectName("panel_title")
        lay.addWidget(title)

        # Barre prompt + bouton
        row = QHBoxLayout()
        self.prompt = QLineEdit()
        self.prompt.setPlaceholderText("Décris l'image à générer (ex: robot cuivre dans un atelier sombre)...")
        self.prompt.setObjectName("input")
        self.prompt.returnPressed.connect(self._generate)
        row.addWidget(self.prompt, 1)
        self.btn_gen = QPushButton("✨ Générer")
        self.btn_gen.setObjectName("primary")
        self.btn_gen.setToolTip("Génère une image (Stable Diffusion local, ~7 s)")
        self.btn_gen.clicked.connect(self._generate)
        row.addWidget(self.btn_gen)
        lay.addLayout(row)

        # Statut
        self.status = QLabel("Prêt. Tape un prompt et clique Générer.")
        self.status.setObjectName("muted")
        lay.addWidget(self.status)

        # Zone image (scrollable)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border:none; background:transparent; }")
        self.img_lbl = QLabel("(aucune image — génère-en une)")
        self.img_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.img_lbl.setMinimumHeight(320)
        self.img_lbl.setStyleSheet("color:%s; font-size:12px;" % t["muted"])
        scroll.setWidget(self.img_lbl)
        lay.addWidget(scroll, 1)

        # Liste des générations
        self.list_lbl = QLabel("Générations récentes :")
        self.list_lbl.setObjectName("muted")
        lay.addWidget(self.list_lbl)
        self._refresh_list()

    def _generate(self):
        text = self.prompt.text().strip()
        if not text:
            self.status.setText("ℹ️ Tape d'abord une description.")
            return
        self.btn_gen.setEnabled(False)
        self.status.setText("⏳ Génération en cours (SD local)...")
        self.img_lbl.setText("⏳ Génération...")
        threading.Thread(target=self._worker, args=(text,), daemon=True).start()

    def _worker(self, text):
        try:
            from modules.image_gen import generate
            res = generate(text)
        except Exception as e:
            res = {"ok": False, "error": str(e)}
        QTimer.singleShot(0, lambda: self._on_done(res))

    def _on_done(self, res):
        self.btn_gen.setEnabled(True)
        if res.get("ok"):
            self.status.setText(f"✅ Image générée ({res.get('seconds', '?')} s, {res.get('size_kb', '?')} KB)")
            pm = QPixmap(res["img"])
            if not pm.isNull():
                self.img_lbl.setPixmap(pm.scaledToWidth(560))
            self._refresh_list()
        else:
            self.status.setText(f"❌ {res.get('error', 'erreur')}")
            self.img_lbl.setText("(échec)")

    def _refresh_list(self):
        try:
            from modules.image_gen import list_images
            r = list_images()
            imgs = r.get("images", []) if r.get("ok") else []
        except Exception:
            imgs = []
        self._images = imgs
        if imgs:
            names = " · ".join(i["name"] for i in imgs[:5])
            self.list_lbl.setText(f"Générations récentes ({len(imgs)}) : {names}")
        else:
            self.list_lbl.setText("Générations récentes : (aucune)")

    def refresh_theme(self):
        """Rafraîchit les couleurs après changement de thème."""
        t = get_t()
        self.img_lbl.setStyleSheet("color:%s; font-size:12px;" % t["muted"])
