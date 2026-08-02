"""ui/panels/image_gen.py - Panneau Générateur d'image (SD local, 100% offline).

Prompt libre -> modules.image_gen.generate() -> PNG -> affichage + liste cliquable.
Thread-safe (QTimer.singleShot) et stylé via themes.py (objectName + QSS).

Fixes appliqués (JOURNAL.md):
- IMG-1: Check deps at __init__ (self._deps_ok), lazy import in worker
- IMG-3: Responsive image width via scroll area viewport
- IMG-4: QListWidget pour générations récentes + double-clic ouvrir
- IMG-5: Watchdog timeout 120s + cleanup
- IMG-6: objectName="gen_image" + QSS via thème (pas hardcode)
- IMG-7: Signal generation_done(dict) émis pour tests/extensibilité
"""
import threading
import time
from pathlib import Path

import gaia_common as gc

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QScrollArea, QListWidget, QListWidgetItem, QFileDialog, QMessageBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QPixmap, QDesktopServices
from PyQt6.QtCore import QUrl

from ui.themes import get_t
from ui.panels.base import PanelBase


class ImageGenPanel(PanelBase):
    """Génère des images via Stable Diffusion local (diffusers, Trust=0)."""

    # IMG-7: Signal for testability/extensibility
    generation_done = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._images = []
        self._deps_ok = self._check_deps()  # IMG-1: Fail fast at init
        self._build_ui()

        # IMG-5: Watchdog state
        self._generation_start_time = 0
        self._watchdog_timer = QTimer(self)
        self._watchdog_timer.setSingleShot(True)
        self._watchdog_timer.timeout.connect(self._on_generation_timeout)

    def _check_deps(self) -> bool:
        """IMG-1: Verify diffusers/torch available at startup."""
        try:
            import diffusers
            import torch
            return True
        except Exception:
            return False

    def _build_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(8)

        # En-tête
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
        # Disable if deps missing
        if not self._deps_ok:
            self.btn_gen.setEnabled(False)
            self.btn_gen.setToolTip("dépendances manquantes: diffusers, torch")
        row.addWidget(self.btn_gen)
        lay.addLayout(row)

        # Paramètres avancés (pliable)
        from PyQt6.QtWidgets import QGroupBox, QFormLayout, QSpinBox, QDoubleSpinBox, QComboBox, QCheckBox
        
        self.advanced_group = QGroupBox("⚙️ Paramètres avancés")
        self.advanced_group.setCheckable(True)
        self.advanced_group.setChecked(False)
        adv_layout = QFormLayout(self.advanced_group)
        adv_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        adv_layout.setFormAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        adv_layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        adv_layout.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapAllRows)
        adv_layout.setSpacing(6)

        # Modèle
        self.model_combo = QComboBox()
        self.model_combo.addItems(["stabilityai/sd-turbo (rapide)", "runwayml/stable-diffusion-v1-5 (qualité)"])
        self.model_combo.setCurrentIndex(0)
        self.model_combo.setToolTip("SD-Turbo = 1 step, très rapide. SD 1.5 = 20 steps, meilleure qualité.")
        adv_layout.addRow("Modèle :", self.model_combo)

        # Résolution
        self.width_spin = QSpinBox()
        self.width_spin.setRange(256, 1024)
        self.width_spin.setSingleStep(64)
        self.width_spin.setValue(512)
        self.width_spin.setToolTip("Largeur de l'image (multiples de 64 recommandés)")
        adv_layout.addRow("Largeur :", self.width_spin)

        self.height_spin = QSpinBox()
        self.height_spin.setRange(256, 1024)
        self.height_spin.setSingleStep(64)
        self.height_spin.setValue(512)
        self.height_spin.setToolTip("Hauteur de l'image (multiples de 64 recommandés)")
        adv_layout.addRow("Hauteur :", self.height_spin)

        # Steps
        self.steps_spin = QSpinBox()
        self.steps_spin.setRange(1, 50)
        self.steps_spin.setValue(1)
        self.steps_spin.setToolTip("Nombre d'étapes de déniosing. SD-Turbo = 1, SD 1.5 = 20-30")
        adv_layout.addRow("Étapes (steps) :", self.steps_spin)

        # Guidance scale
        self.guidance_spin = QDoubleSpinBox()
        self.guidance_spin.setRange(0.0, 20.0)
        self.guidance_spin.setSingleStep(0.5)
        self.guidance_spin.setDecimals(1)
        self.guidance_spin.setValue(0.0)
        self.guidance_spin.setToolTip("Guidance scale. 0 pour SD-Turbo, 7.5 pour SD 1.5")
        adv_layout.addRow("Guidance scale :", self.guidance_spin)

        # Seed
        self.seed_spin = QSpinBox()
        self.seed_spin.setRange(-1, 2147483647)
        self.seed_spin.setValue(-1)
        self.seed_spin.setSpecialValueText("Aléatoire")
        self.seed_spin.setToolTip("Seed pour reproductibilité. -1 = aléatoire")
        adv_layout.addRow("Seed :", self.seed_spin)

        # Negative prompt
        self.negative_prompt = QLineEdit()
        self.negative_prompt.setPlaceholderText("Ce qu'il ne faut PAS dans l'image (ex: flou, laid, déformé...)")
        self.negative_prompt.setObjectName("input")
        self.negative_prompt.setToolTip("Prompt négatif pour exclure certains éléments")
        adv_layout.addRow("Prompt négatif :", self.negative_prompt)

        # Save to custom path
        self.custom_path_check = QCheckBox("Dossier de sortie personnalisé")
        self.custom_path_check.setToolTip("Activer pour choisir le dossier de sauvegarde")
        adv_layout.addRow("", self.custom_path_check)

        self.custom_path_btn = QPushButton("📁 Choisir dossier...")
        self.custom_path_btn.setEnabled(False)
        self.custom_path_btn.clicked.connect(self._choose_custom_path)
        self.custom_path_label = QLabel(str(Path(gc.cfg("base_memory", r"D:\Gaia\memory")) / "generations"))
        self.custom_path_label.setObjectName("muted")
        path_row = QHBoxLayout()
        path_row.addWidget(self.custom_path_btn)
        path_row.addWidget(self.custom_path_label, 1)
        adv_layout.addRow("Dossier sortie :", path_row)

        # Connect checkbox to enable/disable
        self.custom_path_check.toggled.connect(self.custom_path_btn.setEnabled)
        self.custom_path_check.toggled.connect(self.custom_path_label.setEnabled)

        lay.addWidget(self.advanced_group)

        # Statut
        self.status = QLabel("Prêt. Tape un prompt et clique Générer." if self._deps_ok
                             else "❌ Dépendances manquantes: pip install diffusers torch")
        self.status.setObjectName("muted")
        lay.addWidget(self.status)

        # Zone image (scrollable) - IMG-6: objectName for QSS
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setObjectName("gen_scroll")
        scroll.setStyleSheet("QScrollArea { border:none; background:transparent; }")
        self.img_lbl = QLabel("(aucune image — génère-en une)")
        self.img_lbl.setObjectName("gen_image")  # IMG-6
        self.img_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.img_lbl.setMinimumHeight(320)
        # IMG-6: No hardcoded stylesheet - use objectName + theme QSS
        scroll.setWidget(self.img_lbl)
        lay.addWidget(scroll, 1)
        self._scroll = scroll  # Keep ref for responsive width

        # IMG-4: Liste cliquable des générations (QListWidget)
        list_row = QHBoxLayout()
        self.list_lbl = QLabel("Générations récentes :")
        self.list_lbl.setObjectName("muted")
        list_row.addWidget(self.list_lbl)
        list_row.addStretch()
        self.btn_refresh = QPushButton("🔄 Rafraîchir")
        self.btn_refresh.setObjectName("secondary")
        self.btn_refresh.setToolTip("Rafraîchir la liste des images générées")
        self.btn_refresh.clicked.connect(self._refresh_list)
        self.btn_refresh.setFixedWidth(110)
        list_row.addWidget(self.btn_refresh)
        lay.addLayout(list_row)
        self.list_widget = QListWidget()
        self.list_widget.setObjectName("gen_list")
        self.list_widget.setToolTip("Double-clic : afficher l'image")
        self.list_widget.itemDoubleClicked.connect(self._on_list_double_clicked)
        self.list_widget.setMaximumHeight(120)
        lay.addWidget(self.list_widget)

        self._refresh_list()

    def _generate(self):
        text = self.prompt.text().strip()
        if not text:
            self.status.setText("ℹ️ Tape d'abord une description.")
            return
        if not self._deps_ok:
            self.status.setText("❌ Dépendances manquantes (diffusers/torch).")
            return
        self.btn_gen.setEnabled(False)
        self.status.setText("⏳ Génération en cours (SD local)...")
        self.img_lbl.setText("⏳ Génération...")
        self._current_prompt = text  # Store for potential retry

        # Collect advanced parameters
        model = self.model_combo.currentText().split(" ")[0]  # Extract model ID
        width = self.width_spin.value()
        height = self.height_spin.value()
        steps = self.steps_spin.value()
        guidance = self.guidance_spin.value()
        seed = self.seed_spin.value()
        negative = self.negative_prompt.text().strip() or None
        
        # Output directory
        output_dir = None
        if self.custom_path_check.isChecked():
            output_dir = self.custom_path_label.text().strip()
        
        # IMG-5: Start watchdog (120s - SD turbo ~7s, fallback ~30s, generous margin)
        self._generation_start_time = time.time()
        self._watchdog_timer.start(120000)  # 120 seconds

        threading.Thread(target=self._worker, args=(text, model, width, height, steps, guidance, seed, negative, output_dir), daemon=True).start()

    def _worker(self, text, model, width, height, steps, guidance, seed, negative, output_dir):
        try:
            # IMG-1: Import inside worker (lazy) but deps already verified
            from modules.image_gen import generate
            res = generate(
                text=text,
                model=model,
                width=width,
                height=height,
                steps=steps if steps > 0 else None,
                guidance_scale=guidance if guidance > 0 else None,
                seed=seed if seed >= 0 else None,
                negative_prompt=negative,
                output_dir=output_dir if output_dir else None
            )
        except Exception as e:
            res = {"ok": False, "error": str(e)}
        QTimer.singleShot(0, lambda: self._on_done(res))

    def _on_done(self, res):
        self._watchdog_timer.stop()
        self.btn_gen.setEnabled(True)
        if res.get("ok"):
            self.status.setText(f"✅ Image générée ({res.get('seconds', '?')} s, {res.get('size_kb', '?')} KB)")
            pm = QPixmap(res["img"])
            if not pm.isNull():
                # IMG-3: Responsive width based on scroll viewport
                viewport_width = self._scroll.viewport().width()
                target_width = max(300, min(800, viewport_width - 20))
                self.img_lbl.setPixmap(pm.scaledToWidth(target_width, Qt.TransformationMode.SmoothTransformation))
            self._refresh_list()
        else:
            self.status.setText(f"❌ {res.get('error', 'erreur')}")
            self.img_lbl.setText("(échec)")
        # IMG-7: Emit signal for tests/extensibility
        self.generation_done.emit(res)

    def _on_generation_timeout(self):
        """Watchdog triggered - generation took too long."""
        self.status.setText("❌ Timeout génération (>120s).")
        self.img_lbl.setText("(timeout)")
        self.btn_gen.setEnabled(True)

    def _refresh_list(self):
        try:
            from modules.image_gen import list_images
            r = list_images()
            imgs = r.get("images", []) if r.get("ok") else []
        except Exception:
            imgs = []
        self._images = imgs
        self.list_widget.clear()
        if imgs:
            names = " · ".join(i["name"] for i in imgs[:5])
            self.list_lbl.setText(f"Générations récentes ({len(imgs)}) : {names}")
            for img in imgs:
                item = QListWidgetItem(f"{img['name']}  ({img['size_kb']} KB)")
                item.setData(Qt.ItemDataRole.UserRole, img["path"])  # Store path for double-click
                self.list_widget.addItem(item)
        else:
            self.list_lbl.setText("Générations récentes : (aucune)")

    def _on_list_double_clicked(self, item):
        """IMG-4: Double-clic sur liste -> affiche l'image dans le viewer."""
        path = item.data(Qt.ItemDataRole.UserRole)
        if path:
            pm = QPixmap(path)
            if not pm.isNull():
                viewport_width = self._scroll.viewport().width()
                target_width = max(300, min(800, viewport_width - 20))
                self.img_lbl.setPixmap(pm.scaledToWidth(target_width, Qt.TransformationMode.SmoothTransformation))
                self.status.setText(f"📂 Affichage: {Path(path).name}")

    def refresh_theme(self):
        """Rafraîchit les couleurs après changement de thème."""
        t = get_t()
        # IMG-6: No hardcoded stylesheet - QSS via objectName handles it
        # Just trigger update for any dynamic elements
        self.img_lbl.update()
        self.list_widget.update()

    def _choose_custom_path(self):
        """Ouvre un dialogue pour choisir le dossier de sortie personnalisé."""
        from PyQt6.QtWidgets import QFileDialog
        dir_path = QFileDialog.getExistingDirectory(
            self,
            "Choisir le dossier de sortie pour les images générées",
            self.custom_path_label.text(),
            QFileDialog.Option.ShowDirsOnly | QFileDialog.Option.DontResolveSymlinks
        )
        if dir_path:
            self.custom_path_label.setText(dir_path)

    # For potential "open in external app" feature
    def _open_external(self, path):
        QDesktopServices.openUrl(QUrl.fromLocalFile(path))


if __name__ == "__main__":
    # Quick standalone test (requires QApplication)
    import sys
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    from ui.themes import apply_theme_opal
    apply_theme_opal(app, "Gaia Retro 70")
    panel = ImageGenPanel()
    panel.show()
    sys.exit(app.exec())