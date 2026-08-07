"""ui/panels/image_gen.py - Panneau Générateur d'image (SD local, CUDA cores, 100% offline).

- 3 modeles (SD-Turbo / SD 1.5 / SD 2.1) selectables, tous executés sur CUDA quand dispo
- txt2img (prompt libre) ET img2img (charger une image a modifier)
- Rendu final affiché à droite (QSplitter horizontal) ; contrôles à gauche
- Thread-safe (QTimer.singleShot), stylé via themes.py (objectName + QSS)
"""
import threading
import time
from pathlib import Path

import gaia_common as gc

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QScrollArea, QListWidget, QListWidgetItem, QFileDialog, QMessageBox,
    QGroupBox, QFormLayout, QSpinBox, QDoubleSpinBox, QComboBox, QCheckBox,
    QSplitter, QFrame
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QPixmap, QDesktopServices
from PyQt6.QtCore import QUrl

from ui.themes import get_t
from ui.panels.base import PanelBase


class ImageGenPanel(PanelBase):
    """Génère des images via Stable Diffusion local (diffusers, Trust=0, GPU)."""

    generation_done = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._images = []
        self._source_image = None          # chemin de l'image source (img2img)
        self._deps_ok = self._check_deps()
        self._venv_python = self._find_venv_python()  # None si inutile
        self._build_ui()

        # Watchdog state
        self._generation_start_time = 0
        self._watchdog_timer = QTimer(self)
        self._watchdog_timer.setSingleShot(True)
        self._watchdog_timer.timeout.connect(self._on_generation_timeout)
        # Connexion thread-safe : le worker emet generation_done -> _on_done (UI thread)
        self.generation_done.connect(self._on_done)

    def _check_deps(self) -> bool:
        try:
            import diffusers
            import torch
            return True
        except Exception:
            return False

    def _find_venv_python(self):
        """Chemin du python 'full' (venv) qui a torch/diffusers, retrouve SANS
        chemin en dur, pour le fallback subprocess quand on tourne dans l'EXE
        (qui exclut torch/diffusers). NE RENVOIE JAMAIS un python systeme sans
        torch. None si aucun candidat analysable / utilisable."""
        import os
        base = os.environ.get("GAIA_BASE")
        if not base:
            try:
                base = str(Path(gc.cfg("base_memory", "")).parent)
            except Exception:
                base = None
        if not base:
            return None
        candidates = [
            Path(base) / ".venv" / "Scripts" / "python.exe",
            Path(base) / ".venv313" / "Scripts" / "python.exe",
        ]
        for c in candidates:
            if c.exists():
                # verifie que ce python a VRAIMENT torch (subprocess court, 4s)
                if self._has_torch(str(c)):
                    return str(c)
        # -- aucun venv verifie : on NE relèche PAS vers un python systeme
        return None

    def _has_torch(self, py):
        import sys
        import os as _os
        try:
            import subprocess
            env = dict(_os.environ)
            env.pop("PYTHONPATH", None)
            r = subprocess.run(
                [py, "-c", "import torch, diffusers; print('ok')"],
                capture_output=True, encoding="utf-8", errors="replace", text=True, timeout=4,
                cwd=Path(py).resolve().parent.parent.parent if Path(py).exists() else None,
                env=env)
            return r.returncode == 0 and 'ok' in r.stdout
        except Exception:
            return False

    def _cli_path(self):
        """Chemin absolu du CLI de generation (modules/image_gen_cli.py).
        En exe (frozen) il vit dans _MEIPASS/modules ; sinon dans le repo."""
        import sys
        try:
            if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
                return Path(sys._MEIPASS) / "modules" / "image_gen_cli.py"
        except Exception:
            pass
        return Path(__file__).resolve().parent.parent.parent / "modules" / "image_gen_cli.py"

    def _build_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(8)

        title = QLabel("🎨 Générateur d'image")
        title.setObjectName("panel_title")
        lay.addWidget(title)

        # ---------------- SPLITTER : contrôles (gauche) | rendu final (droite) ----
        splitter = QSplitter(Qt.Orientation.Horizontal)
        lay.addWidget(splitter, 1)

        # ============ COLONNE GAUCHE : contrôles ============
        left = QWidget()
        lf = QVBoxLayout(left)
        lf.setContentsMargins(0, 0, 8, 0)
        lf.setSpacing(8)

        # --- Modele (3 choix) ---
        mdl_row = QHBoxLayout()
        lbl_mdl = QLabel("🧠 Modèle :")
        lbl_mdl.setObjectName("muted")
        mdl_row.addWidget(lbl_mdl)
        self.model_combo = QComboBox()
        try:
            from modules.image_gen import MODELS
            for m in MODELS:
                self.model_combo.addItem(m["label"], m["id"])
        except Exception:
            self.model_combo.addItem("stabilityai/sd-turbo", "stabilityai/sd-turbo")
            self.model_combo.addItem("runwayml/stable-diffusion-v1-5", "runwayml/stable-diffusion-v1-5")
        self.model_combo.setCurrentIndex(0)
        self.model_combo.setToolTip("3 modèles dispo, tous exécutés sur les cores CUDA de la RTX 4070 Ti.")
        mdl_row.addWidget(self.model_combo, 1)
        lf.addLayout(mdl_row)

        # --- Barre prompt ---
        row = QHBoxLayout()
        self.prompt = QLineEdit()
        self.prompt.setPlaceholderText("Décris l'image à générer (ex: robot cuivre, atelier sombre)...")
        self.prompt.setObjectName("input")
        self.prompt.returnPressed.connect(self._generate)
        row.addWidget(self.prompt, 1)
        self.btn_gen = QPushButton("✨ Générer")
        self.btn_gen.setObjectName("primary")
        self.btn_gen.setToolTip("Génère l'image (Stable Diffusion sur CUDA)")
        self.btn_gen.clicked.connect(self._generate)
        if not self._deps_ok and not self._venv_python:
            self.btn_gen.setEnabled(False)
            self.btn_gen.setToolTip("dépendances manquantes: diffusers, torch (et aucun python venv trouvé)")
        elif not self._deps_ok:
            # EXE sans torch/diffusers : on peut quand meme generer via subprocess venv
            self.btn_gen.setToolTip("Génère via le Python du venv (torch/diffusers) en subprocess")
        row.addWidget(self.btn_gen)
        lf.addLayout(row)

        # --- Zone "charger une image à modifier" (img2img) ----
        src_frame = QFrame()
        src_frame.setObjectName("src_frame")
        src_lay = QVBoxLayout(src_frame)
        src_lay.setContentsMargins(8, 6, 8, 6)
        src_lay.setSpacing(4)
        src_title = QLabel("🖼️ Modifier une image existante (IMG2IMG)")
        src_title.setObjectName("muted")
        src_lay.addWidget(src_title)
        src_btn_row = QHBoxLayout()
        self.btn_load = QPushButton("📂 Charger une image à modifier...")
        self.btn_load.setObjectName("secondary")
        self.btn_load.setToolTip("Ouvre le sélecteur de fichier. L'image choisie sert de base au rendu.")
        self.btn_load.clicked.connect(self._choose_source_image)
        src_btn_row.addWidget(self.btn_load)
        self.btn_clear_src = QPushButton("✕")
        self.btn_clear_src.setFixedWidth(32)
        self.btn_clear_src.setObjectName("secondary")
        self.btn_clear_src.setToolTip("Retirer l'image source (retour en mode texte seul)")
        self.btn_clear_src.clicked.connect(self._clear_source)
        self.btn_clear_src.setEnabled(False)
        src_btn_row.addWidget(self.btn_clear_src)
        src_lay.addLayout(src_btn_row)
        self.src_label = QLabel("Aucune image chargée — génération en mode texte.")
        self.src_label.setObjectName("muted")
        self.src_label.setWordWrap(True)
        src_lay.addWidget(self.src_label)
        # Strength (intensité de modification)
        str_row = QHBoxLayout()
        str_lbl = QLabel("Intensité :")
        str_lbl.setObjectName("muted")
        str_row.addWidget(str_lbl)
        self.strength_slider = QDoubleSpinBox()
        self.strength_slider.setRange(0.1, 1.0)
        self.strength_slider.setSingleStep(0.05)
        self.strength_slider.setDecimals(2)
        self.strength_slider.setValue(0.6)
        self.strength_slider.setToolTip("0.1 = quasi identique à l'original · 1.0 = réinvention complète")
        str_row.addWidget(self.strength_slider, 1)
        src_lay.addLayout(str_row)
        lf.addWidget(src_frame)

        # --- Paramètres avancés (pliable) ---
        self.advanced_group = QGroupBox("⚙️ Paramètres avancés")
        self.advanced_group.setCheckable(True)
        self.advanced_group.setChecked(False)
        adv = QFormLayout(self.advanced_group)
        adv.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)

        self.width_spin = QSpinBox(); self.width_spin.setRange(256, 1024); self.width_spin.setSingleStep(64)
        self.width_spin.setValue(512); self.width_spin.setToolTip("Largeur (multiples de 64)")
        adv.addRow("Largeur :", self.width_spin)
        self.height_spin = QSpinBox(); self.height_spin.setRange(256, 1024); self.height_spin.setSingleStep(64)
        self.height_spin.setValue(512); self.height_spin.setToolTip("Hauteur (multiples de 64)")
        adv.addRow("Hauteur :", self.height_spin)
        self.steps_spin = QSpinBox(); self.steps_spin.setRange(1, 50); self.steps_spin.setValue(1)
        self.steps_spin.setToolTip("Étapes de dénosing. SD-Turbo=1, SD 1.5/2.1=20-30")
        adv.addRow("Étapes (steps) :", self.steps_spin)
        self.guidance_spin = QDoubleSpinBox(); self.guidance_spin.setRange(0.0, 20.0); self.guidance_spin.setSingleStep(0.5)
        self.guidance_spin.setDecimals(1); self.guidance_spin.setValue(0.0)
        self.guidance_spin.setToolTip("Guidance. Turbo=0, SD 1.5/2.1=7.5")
        adv.addRow("Guidance scale :", self.guidance_spin)
        self.seed_spin = QSpinBox(); self.seed_spin.setRange(-1, 2147483647); self.seed_spin.setValue(-1)
        self.seed_spin.setSpecialValueText("Aléatoire"); self.seed_spin.setToolTip("Seed (-1 = aléatoire)")
        adv.addRow("Seed :", self.seed_spin)
        self.negative_prompt = QLineEdit()
        self.negative_prompt.setPlaceholderText("Ce qu'il ne faut PAS (flou, laid, déformé...)")
        self.negative_prompt.setObjectName("input")
        adv.addRow("Prompt négatif :", self.negative_prompt)
        lf.addWidget(self.advanced_group)

        # --- Statut ---
        if self._deps_ok:
            self.status = QLabel("Prêt. Tape un prompt et clique Générer.")
        elif self._venv_python:
            self.status = QLabel("⚡ Mode subprocess venv : génère via Python (torch/diffusers), CUDA dispo.")
        else:
            self.status = QLabel("❌ Dépendances manquantes: pip install diffusers torch")
        self.status.setObjectName("muted")
        self.status.setWordWrap(True)
        lf.addWidget(self.status)

        # --- Liste générations récentes ---
        list_row = QHBoxLayout()
        self.list_lbl = QLabel("Générations récentes :")
        self.list_lbl.setObjectName("muted")
        list_row.addWidget(self.list_lbl)
        list_row.addStretch()
        self.btn_refresh = QPushButton("🔄 Rafraîchir")
        self.btn_refresh.setObjectName("secondary")
        self.btn_refresh.setFixedWidth(110)
        self.btn_refresh.clicked.connect(self._refresh_list)
        list_row.addWidget(self.btn_refresh)
        lf.addLayout(list_row)
        self.list_widget = QListWidget()
        self.list_widget.setObjectName("gen_list")
        self.list_widget.setMaximumHeight(140)
        self.list_widget.itemDoubleClicked.connect(self._on_list_double_clicked)
        lf.addWidget(self.list_widget)

        splitter.addWidget(left)

        # ============ COLONNE DROITE : rendu final ============
        right = QWidget()
        rf = QVBoxLayout(right)
        rf.setContentsMargins(8, 0, 0, 0)
        rf.setSpacing(6)
        rendu_lbl = QLabel("🖼️ Rendu final")
        rendu_lbl.setObjectName("muted")
        rf.addWidget(rendu_lbl)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setObjectName("gen_scroll")
        scroll.setStyleSheet("QScrollArea { border:none; background:transparent; }")
        self.img_lbl = QLabel("(aucune image — génère-en une)")
        self.img_lbl.setObjectName("gen_image")
        self.img_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.img_lbl.setMinimumHeight(360)
        scroll.setWidget(self.img_lbl)
        rf.addWidget(scroll, 1)
        self._scroll = scroll

        splitter.addWidget(right)
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 3)

        self._refresh_list()

    # ---------------- Source image (img2img) ----------------
    def _choose_source_image(self):
        """Ouvre le sélecteur pour choisir l'image à modifier."""
        fd = QFileDialog(self, "Choisir une image à modifier",
                         str(Path.home()), "Images (*.png *.jpg *.jpeg *.webp *.bmp)")
        if fd.exec():
            files = fd.selectedFiles()
            if files:
                self._set_source(files[0])

    def _set_source(self, path):
        self._source_image = path
        self.src_label.setText(f"🖼️ Source : {Path(path).name}")
        self.btn_clear_src.setEnabled(True)
        self.status.setText(f"📂 Mode IMG2IMG actif — image « {Path(path).name} » comme base.")

    def _clear_source(self):
        self._source_image = None
        self.btn_clear_src.setEnabled(False)
        self.src_label.setText("Aucune image chargée — mode génération texte.")

    # ---------------- Génération ----------------
    def _generate(self):
        # Verrou anti-double-clic : ne jamais lancer 2 subprocess simultanés.
        if getattr(self, "_busy", False):
            self.status.setText("⏳ Génération déjà en cours, patiente...")
            return
        text = self.prompt.text().strip()
        if not text:
            self.status.setText("ℹ️ Tape d'abord une description.")
            return
        if not self._deps_ok and not self._venv_python:
            self.status.setText("❌ Dépendances manquantes (diffusers/torch).")
            return
        self._busy = True
        self.btn_gen.setEnabled(False)
        mode = "IMG2IMG" if self._source_image else "TXT2IMG"
        voie = "subprocess venv" if (not self._deps_ok and self._venv_python) else "GPU CUDA"
        self.status.setText(f"⏳ Génération en cours ({mode}, {voie})...")
        self.img_lbl.setText(f"⏳ Génération... ({mode})")

        model = self.model_combo.currentData()  # id du modèle
        width = self.width_spin.value()
        height = self.height_spin.value()
        steps = self.steps_spin.value()
        guidance = self.guidance_spin.value()
        seed = self.seed_spin.value()
        negative = self.negative_prompt.text().strip() or None
        init_image = self._source_image
        strength = self.strength_slider.value()

        self._generation_start_time = time.time()
        self._watchdog_timer.start(180000)

        threading.Thread(target=self._worker, args=(
            text, model, width, height, steps, guidance, seed, negative,
            init_image, strength), daemon=True).start()

    def _worker(self, text, model, width, height, steps, guidance, seed, negative, init_image, strength):
        # Priorité : generation directe si torch/diffusers importables (mode venv python)
        # sinon fallback subprocess via le python complet du venv (mode EXE qui exclut torch).
        if self._deps_ok or not self._venv_python:
            try:
                from modules.image_gen import generate
                res = generate(
                    text=text, model=model, width=width, height=height,
                    steps=steps if steps > 0 else None,
                    guidance_scale=guidance if guidance > 0 else None,
                    seed=seed if seed >= 0 else None,
                    negative_prompt=negative,
                    init_image=init_image, strength=strength,
                )
            except Exception as e:
                res = {"ok": False, "error": str(e)}
        else:
            res = self._generate_subprocess(
                text, model, width, height, steps, guidance, seed, negative,
                init_image, strength)
        # Signal thread-safe (QTimer.singleShot depuis un thread worker est non fiable)
        self.generation_done.emit(res)

    def _generate_subprocess(self, text, model, width, height, steps, guidance, seed, negative, init_image, strength):
        """EXE sans torch : delègue la génération au python du venv (CLI JSON)."""
        import json
        import subprocess
        params = {
            "text": text, "model": model, "width": width, "height": height,
            "steps": steps if steps > 0 else None,
            "guidance_scale": guidance if guidance > 0 else None,
            "seed": seed if seed >= 0 else None,
            "negative_prompt": negative,
            "name": f"gen_{int(time.time())}",
        }
        if init_image:
            params["init_image"] = init_image
            params["strength"] = strength
        py = self._venv_python
        cli = self._cli_path()
        py = Path(py)
        # Environnement ISOLE : on deconnecte le venv Hermes (fuite sys.path ->
        # tokenizers 0.23.1 parasite) en passant un PATH minimal + PYTHONPATH vide.
        # On garde les vars home (huggingface_hub a besoin de HOME/USERPROFILE).
        import os as _os
        clean_env = {
            "PATH": str(py.parent) + _os.pathsep + r"C:\Windows\System32" + _os.pathsep + r"C:\Windows",
            "PYTHONPATH": "",
            "SYSTEMROOT": _os.environ.get("SYSTEMROOT", r"C:\Windows"),
            "GAIA_BASE": _os.environ.get("GAIA_BASE", ""),
            "TEMP": _os.environ.get("TEMP", r"C:\Windows\Temp"),
            "TMP": _os.environ.get("TMP", r"C:\Windows\Temp"),
            "HOME": _os.environ.get("HOME", _os.environ.get("USERPROFILE", r"C:\Users\sangoku")),
            "USERPROFILE": _os.environ.get("USERPROFILE", r"C:\Users\sangoku"),
            "HOMEDRIVE": _os.environ.get("HOMEDRIVE", r"C:"),
            "HOMEPATH": _os.environ.get("HOMEPATH", r"\Users\sangoku"),
        }
        try:
            proc = subprocess.run(
                [str(py), str(cli), json.dumps(params)],
                capture_output=True, encoding="utf-8", errors="replace", text=True, timeout=300,
                env=clean_env, cwd=str(py.parent.parent.parent))
            out = proc.stdout.strip()
            if out:
                res = json.loads(out.splitlines()[-1])
            elif proc.returncode != 0:
                res = {"ok": False, "error": (proc.stderr or proc.stdout or "")[:300]}
            else:
                res = {"ok": False, "error": "sortie vide"}
        except Exception as e:
            res = {"ok": False, "error": f"subprocess venv: {e}"}
        # le CLI retourne un chemin ; verifie que le fichier existe
        imgp = res.get("img")
        if res.get("ok") and imgp and not Path(imgp).exists():
            res = {"ok": False, "error": "image non trouvee: " + imgp}
        return res

    def _on_done(self, res):
        self._watchdog_timer.stop()
        self._busy = False
        self.btn_gen.setEnabled(True)
        if res.get("ok"):
            mode = "IMG2IMG" if res.get("img2img") else "TXT2IMG"
            self.status.setText(f"✅ {mode} : {res.get('seconds','?')} s · {res.get('size_kb','?')} KB · modèle {res.get('model','?')}")
            pm = QPixmap(res["img"])
            if not pm.isNull():
                vw = self._scroll.viewport().width()
                tw = max(300, min(900, vw - 20))
                self.img_lbl.setPixmap(pm.scaledToWidth(tw, Qt.TransformationMode.SmoothTransformation))
            self._refresh_list()
        else:
            self.status.setText(f"❌ {res.get('error', 'erreur')}")
            self.img_lbl.setText("(échec)")
        self.generation_done.emit(res)

    def _on_generation_timeout(self):
        self._busy = False
        self.status.setText("❌ Timeout génération (>180s).")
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
                item.setData(Qt.ItemDataRole.UserRole, img["path"])
                self.list_widget.addItem(item)
        else:
            self.list_lbl.setText("Générations récentes : (aucune)")

    def _on_list_double_clicked(self, item):
        path = item.data(Qt.ItemDataRole.UserRole)
        if path:
            pm = QPixmap(path)
            if not pm.isNull():
                vw = self._scroll.viewport().width()
                tw = max(120, min(900, vw - 20))
                self.img_lbl.setPixmap(pm.scaledToWidth(tw, Qt.TransformationMode.SmoothTransformation))
                self.status.setText(f"📂 Affichage : {Path(path).name}")

    def refresh_theme(self):
        t = get_t()
        self.img_lbl.update()
        self.list_widget.update()

    def _open_external(self, path):
        QDesktopServices.openUrl(QUrl.fromLocalFile(path))


if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    from ui.themes import apply_theme_opal
    apply_theme_opal(app, "Gaia Retro 70")
    p = ImageGenPanel()
    p.show()
    sys.exit(app.exec())