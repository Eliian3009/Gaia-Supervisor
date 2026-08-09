"""ui/panels/creator3d.py — Générateur de Création 3D (branche modules/gaia_3d).

Prompt texte -> Gaia génère un STL (LLM -> JSON -> CadQuery daemon -> STL).
Visualisation en direct (STLViewer) + texture vieux cuir (thème).
100% offline. Toutes les mises à jour UI passent par QTimer.singleShot
(le générateur tourne dans un thread worker — jamais de touches UI directes).

Fixes appliqués (JOURNAL.md):
- C3D-1: Hardcode D:\Gaia -> gc.cfg("base_models")
- C3D-2: subprocess.Popen(shell=True) -> QDesktopServices.openUrl (cross-platform)
- C3D-3: Timer 8s gardé + signal models_changed pour refresh immédiat
- C3D-4: Import gaia_3d top-level (pas dans worker)
- C3D-5: QListWidgetItem.setData(Qt.UserRole, name) au lieu de parse texte
- C3D-6/C3D-7: Watchdog timeout 200s + finally pour set_busy(False)
- Viewer.stl_opened signal connecté pour sync liste
"""
import threading
import time
from pathlib import Path

from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit,
    QLineEdit, QListWidget, QListWidgetItem, QMessageBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QUrl
from PyQt6.QtGui import QDesktopServices

from ui.themes import get_t
from ui.panels.base import PanelBase
from ui.widgets.viewer3d import STLViewer
import gaia_common as gc

# C3D-4: Import gaia_3d at module level (single import, cached)
import gaia_3d


class Creator3DPanel(PanelBase):
    """Générateur 3D : prompt -> STL + visualisation live + liste modèles."""

    # C3D-3: Signal for immediate list refresh after generation
    models_changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("creator3d")
        main = QHBoxLayout(self)
        main.setContentsMargins(10, 10, 10, 10)
        main.setSpacing(10)

        # ===== Colonne gauche (contrôle) =====
        left = QVBoxLayout()
        left.setSpacing(8)
        self.title_lbl = QLabel("🧊  Générateur de Création 3D")
        left.addWidget(self.title_lbl)

        left.addWidget(QLabel("📝 Description de la pièce :"))
        self.prompt = QTextEdit()
        self.prompt.setMaximumHeight(70)
        self.prompt.setPlaceholderText(
            "ex: un support de téléphone inclinable, 60mm de large, trou pour vis M3")
        left.addWidget(self.prompt)

        row = QHBoxLayout()
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("nom du modèle (optionnel)")
        self.btn_gen = QPushButton("⚙ GÉNÉRER")
        self.btn_gen.setObjectName("primary")
        self.btn_gen.setToolTip("Génère un modèle 3D (STL) depuis la description")
        self.btn_gen.clicked.connect(self.generate)
        row.addWidget(self.name_edit)
        row.addWidget(self.btn_gen)
        left.addLayout(row)

        self.status = QLabel("Prêt.")
        self.status.setObjectName("muted")
        left.addWidget(self.status)

        left.addWidget(QLabel("📦 Résultat :"))
        self.result = QTextEdit()
        self.result.setReadOnly(True)
        self.result.setMaximumHeight(110)
        left.addWidget(self.result)

        left.addWidget(QLabel("📚 Modèles existants :"))
        self.models = QListWidget()
        self.models.setToolTip("Double-clic : ouvrir le modèle dans le viewer")
        self.models.itemDoubleClicked.connect(self._open_model)
        left.addWidget(self.models, 1)

        # ===== Colonne droite (visualisation live) =====
        right = QVBoxLayout()
        right.setSpacing(6)
        right.addWidget(QLabel("👁  Visualisation en direct :"))
        self.viewer = STLViewer()
        right.addWidget(self.viewer, 1)
        # Connect viewer signal for sync (V3D-3)
        self.viewer.stl_opened.connect(self._on_viewer_stl_opened)
        # boutons viewer
        vrow = QHBoxLayout()
        self.btn_open = QPushButton("📂 Ouvrir STL")
        self.btn_open.setToolTip("Ouvre le dernier modèle généré dans l'application par défaut")
        self.btn_open.clicked.connect(self._open_current)
        vrow.addWidget(self.btn_open)
        right.addLayout(vrow)

        main.addLayout(left, 3)
        main.addLayout(right, 2)

        self._current_stl = None
        self._apply_styles()
        self._refresh_models()
        # C3D-3: Timer gardé pour fallback + signal models_changed pour immédiat
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._refresh_models)
        self._timer.start(8000)
        # Connect signal to refresh
        self.models_changed.connect(self._refresh_models)

        # C3D-6/C3D-7: Watchdog state
        self._generation_start_time = 0
        self._watchdog_timer = QTimer(self)
        self._watchdog_timer.setSingleShot(True)
        self._watchdog_timer.timeout.connect(self._on_generation_timeout)

    def _apply_styles(self):
        """Styles locaux depuis le thème courant (rejoués par refresh_theme)."""
        t = get_t()
        self.title_lbl.setStyleSheet(
            f"font-size:15px; font-weight:600; color:{t['accent']};")
        self.prompt.setStyleSheet(f"""
            QTextEdit {{ background:{t['panel2']}; color:{t['ink']};
                border:2px inset {t['line']}; border-radius:2px; padding:6px;
                font-family:'Consolas','Courier New',monospace; font-size:12px; }}
        """)
        self.result.setStyleSheet(f"""
            QTextEdit {{ background:{t['panel2']}; color:{t['accent']};
                border:2px inset {t['line']}; border-radius:2px; padding:6px;
                font-family:'Consolas','Courier New',monospace; font-size:11px; }}
        """)
        self.viewer.refresh_theme()

    def refresh_theme(self):
        self._apply_styles()

    def generate(self):
        prompt = self.prompt.toPlainText().strip()
        if not prompt:
            self.status.setText("⚠️ Entrez une description.")
            return
        self.btn_gen.setEnabled(False)
        self.status.setText("⏳ Génération en cours (LLM -> CAD)...")
        self.result.setPlainText("")
        self.viewer.set_busy(True)
        name = self.name_edit.text().strip() or None

        # C3D-6/C3D-7: Start watchdog (200s timeout - generous for LLM+CAD)
        self._generation_start_time = time.time()
        self._watchdog_timer.start(200000)  # 200 seconds

        threading.Thread(target=self._do_generate, args=(prompt, name),
                        daemon=True).start()

    def _do_generate(self, prompt, name):
        try:
            # C3D-4: Use top-level imported gaia_3d
            d = gaia_3d.generate(prompt, name=name)
            if d.get("ok"):
                txt = (f"✅ {d['name']}\n"
                       f"📄 {d['stl']}\n"
                       f"💾 {d.get('size_kb')} KB | vol={d.get('volume')} | "
                       f"verts={d.get('verts')}\n"
                       f"📐 spec: {d.get('spec')}")
                QTimer.singleShot(0, lambda: self._on_generated(d.get('stl'), txt))
            else:
                err = f"❌ {d.get('error')}"
                QTimer.singleShot(0, lambda: self._on_failed(err))
        except Exception as e:
            QTimer.singleShot(0, lambda: self._on_failed(f"❌ {e}"))
        finally:
            # C3D-7: Ensure watchdog stopped and busy cleared on any exit path
            QTimer.singleShot(0, self._cleanup_generation)

    def _cleanup_generation(self):
        """Called via QTimer.singleShot to ensure UI thread execution."""
        self._watchdog_timer.stop()
        self.viewer.set_busy(False)
        self.btn_gen.setEnabled(True)

    def _on_generation_timeout(self):
        """Watchdog triggered - generation took too long."""
        self.status.setText("❌ Timeout génération (>200s).")
        self.result.setPlainText("❌ Timeout: la génération a pris trop de temps.")
        self._cleanup_generation()

    def _on_generated(self, stl, txt):
        self.result.setPlainText(txt)
        self.status.setText("✅ STL généré.")
        self._current_stl = stl
        self.viewer.set_stl(stl)
        # C3D-3: Emit signal for immediate refresh (timer also runs periodically)
        self.models_changed.emit()

    def _on_failed(self, err):
        self.result.setPlainText(err)
        self.status.setText("❌ Échec.")
        # _cleanup_generation called via finally in _do_generate

    def _refresh_models(self):
        try:
            d = gaia_3d.list_models()
            self.models.clear()
            for m in d.get("models", []):
                item = QListWidgetItem(f"{m['name']}  ({m['size_kb']} KB)")
                # C3D-5: Store actual name in UserRole for robust retrieval
                item.setData(Qt.ItemDataRole.UserRole, m['name'])
                self.models.addItem(item)
        except Exception:
            pass

    def _open_model(self, item):
        # C3D-5: Retrieve name from UserRole (robust vs text parsing)
        name = item.data(Qt.ItemDataRole.UserRole)
        if not name:
            # Fallback: parse from text (old format)
            name = item.text().split("  (")[0]
        # C3D-1: Use gc.cfg("base_models") instead of hardcoded D:\Gaia
        models_dir = Path(gc.cfg("base_models", r"D:\Gaia\models"))
        stl = models_dir / f"{name}.stl"
        if stl.exists():
            self._current_stl = str(stl)
            self.viewer.set_stl(str(stl))
            # C3D-2: Use QDesktopServices.openUrl (cross-platform, no shell=True)
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(stl)))
        else:
            QMessageBox.information(self, "Gaia", f"{stl} introuvable")

    def _open_current(self):
        if self._current_stl and Path(self._current_stl).exists():
            # C3D-2: QDesktopServices instead of subprocess
            QDesktopServices.openUrl(QUrl.fromLocalFile(self._current_stl))
        else:
            self.status.setText("ℹ️ Aucun modèle à ouvrir — générez-en un d'abord.")

    def _on_viewer_stl_opened(self, path: str):
        """Slot connecté au signal viewer.stl_opened (V3D-3)."""
        self._current_stl = path
        self._refresh_models()
        self.status.setText(f"📂 Ouvert: {Path(path).name}")