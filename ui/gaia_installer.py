#!/usr/bin/env python3
"""
ui/gaia_installer.py — Installeur graphique PyQt6 V1600.

GUI native : barre de progression + checkbox "Lancer au démarrage" + raccourci Bureau.
Zero UAC — installe dans %LOCALAPPDATA%\Gaia-Opal.
Trust=0 — locale uniquement.

Usage :
    python ui/gaia_installer.py --source dist/Gaia-Opal-1.0_Final
    python ui/gaia_installer.py --source dist/Gaia-Opal-1.0_Final --launch
"""
import os
import sys
import shutil
import getpass
import logging
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from scripts.gaia_release import dist_stamp, exe_name  # noqa: E402

from PyQt6.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QColor, QIcon, QPixmap, QPainter
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QProgressBar, QCheckBox, QFileDialog,
    QMessageBox, QStyle, QFrame
)

log = logging.getLogger("gaia.ui.installer")
APP_NAME = "Gaia-Opal"
DEFAULT_SOURCE = f"dist/{dist_stamp()}"
EXE_NAME = exe_name()
SIGNED_EXE = exe_name().replace(".exe", "-signed.exe")
INSTALL_DIR = Path(os.environ.get("LOCALAPPDATA", f"C:/Users/{getpass.getuser()}/AppData/Local")) / "Gaia-Opal"

class InstallWorker(QThread):
    """Thread d'installation (non bloquant UI)."""
    progress = pyqtSignal(int, str)
    finished = pyqtSignal(bool, str)
    error = pyqtSignal(str)

    def __init__(self, source: str, dest: Path, launch: bool = False, startup: bool = False) -> None:
        super().__init__()
        self.source = Path(source).resolve()
        self.dest = dest
        self.launch = launch
        self.startup = startup

    def run(self) -> None:
        try:
            self.progress.emit(10, "Vérification source...")
            if not self.source.exists():
                self.finished.emit(False, f"Source introuvable: {self.source}")
                return
            self.progress.emit(25, "Création dossier destination...")
            self.dest.mkdir(parents=True, exist_ok=True)
            self.progress.emit(50, "Copie des fichiers Gaia-Opal (build signé)...")
            items = list(self.source.iterdir())
            total = max(len(items),1)
            for i, item in enumerate(items):
                dst = self.dest / item.name
                if item.is_dir():
                    if dst.exists(): shutil.rmtree(dst)
                    shutil.copytree(item, dst, dirs_exist_ok=True)
                else:
                    shutil.copy2(item, dst)
                self.progress.emit(50+int((i/total)*25), f"Copie {item.name}...")
            # Raccourci vers EXE signé
            app_exe = self.dest / f"{APP_NAME}.exe"
            signed_src = self.dest / SIGNED_EXE
            if signed_src.exists(): shutil.copy2(signed_src, app_exe)
            elif (self.dest / EXE_NAME).exists(): shutil.copy2(self.dest / EXE_NAME, app_exe)
            else: self.finished.emit(False, "EXE introuvable"); return
            self.progress.emit(80, "Création raccourci Bureau...")
            self._create_shortcut(app_exe)
            self.progress.emit(90, "Configuration terminée")
            if self.startup: self._add_startup()
            if self.launch and os.name=="nt":
                self.progress.emit(95, "Lancement Gaia-Opal...")
                os.startfile(str(app_exe))
            self.progress.emit(100, "Installation terminée ✅")
            self.finished.emit(True, f"Installé dans {self.dest}")
        except Exception as exc:
            log.error(f"[V1600] install: {exc}")
            self.error.emit(str(exc))

    def _create_shortcut(self, exe: Path):
        try:
            import win32com.client as win32
            sh = win32.Dispatch("WScript.Shell")
            d = Path(os.environ.get("PUBLIC","."), "Desktop")
            if not d.exists(): d = Path(os.environ["USERPROFILE"], "Desktop")
            lnk = d / f"{APP_NAME}.lnk"
            sc = sh.CreateShortcut(str(lnk))
            sc.TargetPath = str(exe); sc.WorkingDirectory = str(self.dest)
            sc.WindowStyle = 1; sc.Description = f"{APP_NAME} — IA locale (Trust=0)"
            sc.IconLocation = str(exe); sc.Save()
            self._lnk_path = lnk
        except ImportError:
            d = Path(os.environ.get("USERPROFILE",".")); 
            bat = d / "Desktop" / f"{APP_NAME}-launcher.bat"
            bat.write_text(f'@echo off\ncd /d "{self.dest}"\n"{exe}"\n', encoding="utf-8")
            self._lnk_path = bat

    def _add_startup(self):
        sd = Path(os.environ.get("APPDATA",".")); sd.mkdir(parents=True, exist_ok=True)
        src = getattr(self, "_lnk_path", None)
        if src and Path(src).exists():
            shutil.copy2(src, sd / Path(src).name)


class InstallerWindow(QMainWindow):
    """Fenêtre principale — GUI Qt6 installateur Gaia-Opal V1600."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} — Installeur (Zero UAC, Trust=0)")
        self.setFixedSize(540, 380)
        self._source = DEFAULT_SOURCE
        self._dest = INSTALL_DIR
        self._worker: Optional[InstallWorker] = None
        self._setup_ui()
        self.setStyleSheet("""
            QMainWindow { background-color: #1a1a2e; color: #f8f9fa; }
            QProgressBar { border: 1px solid #0f3460; border-radius: 4px; text-align: center; background: #0f3460; }
            QProgressBar::chunk { background-color: #4cc9f0; }
            QPushButton { background: #0f3460; border: 1px solid #4cc9f0; border-radius: 4px; padding: 6px 14px; font: 400 12px 'Segoe UI'; }
            QPushButton:hover { background: #4cc9f0; color: #1a1a2e; }
            QPushButton:disabled { background: #555; border-color: #555; }
            QCheckBox { font: 400 11px 'Segoe UI'; padding: 2px; }
        """)

    def _setup_ui(self) -> None:
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        # Header
        hdr = QLabel(f"🚀 Installation de {APP_NAME}")
        hdr.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        layout.addWidget(hdr)

        sub = QLabel("Zero UAC — installe dans %LOCALAPPDATA%\\Gaia-Opal")
        sub.setStyleSheet("color: #888;")
        layout.addWidget(sub)

        # Source selector
        src_box = QHBoxLayout()
        src_box.addWidget(QLabel("📁 Build source :"))
        self._src_edit = __import__("PyQt6.QtWidgets", fromlist=["QLineEdit"]).QLineEdit(DEFAULT_SOURCE)
        self._src_edit.setReadOnly(True)
        src_box.addWidget(self._src_edit, stretch=3)
        btn = QPushButton("📂 Changer")
        btn.setToolTip("Choisir un autre dossier de build source")
        btn.clicked.connect(self._browse_source)
        src_box.addWidget(btn)
        layout.addLayout(src_box)

        # Dest edit
        dest_edit = __import__("PyQt6.QtWidgets", fromlist=["QLineEdit"]).QLineEdit(str(self._dest))
        dest_edit.setReadOnly(True)
        layout.addWidget(dest_edit)

        # Checkboxes
        self._chk_launch = __import__("PyQt6.QtWidgets", fromlist=["QCheckBox"]).QCheckBox("Lancer Gaia-Opal après installation")
        self._chk_startup = __import__("PyQt6.QtWidgets", fromlist=["QCheckBox"]).QCheckBox("Démarrage automatique au login")
        layout.addWidget(self._chk_launch)
        layout.addWidget(self._chk_startup)

        # Progress bar
        self._progress = __import__("PyQt6.QtWidgets", fromlist=["QProgressBar"]).QProgressBar()
        self._progress.setTextVisible(True)
        self._status = QLabel("Prêt à installer — cliquez sur Démarrer")
        layout.addWidget(self._progress)
        layout.addWidget(self._status)

        # Buttons
        btn_box = QHBoxLayout()
        self._btn_start = QPushButton("▶️ Démarrer l'installation")
        self._btn_start.setToolTip("Lancer l'installation de Gaia-Opal")
        self._btn_start.clicked.connect(self._start)
        self._btn_cancel = QPushButton("✖ Annuler")
        self._btn_cancel.setToolTip("Fermer l'installeur sans installer")
        self._btn_cancel.clicked.connect(self.close)
        btn_box.addStretch()
        btn_box.addWidget(self._btn_start)
        btn_box.addWidget(self._btn_cancel)
        layout.addLayout(btn_box)

        self.setCentralWidget(w)

    def _browse_source(self) -> None:
        d = QFileDialog.getExistingDirectory(self, "Sélectionner build source", "dist")
        if d:
            self._src_edit.setText(d)
            self._source = d

    def _start(self) -> None:
        self._btn_start.setEnabled(False)
        self._btn_cancel.setEnabled(False)
        self._status.setText("Installation en cours...")
        self._worker = InstallWorker(self._source, self._dest,
                                     launch=self._chk_launch.isChecked(),
                                     startup=self._chk_startup.isChecked())
        self._worker.progress.connect(self._on_progress)
        self._worker.finished.connect(self._on_finished)
        self._worker.error.connect(self._on_error)
        self._worker.start()

    def _on_progress(self, pct: int, msg: str) -> None:
        self._progress.setValue(pct)
        self._status.setText(msg)

    def _on_finished(self, ok: bool, msg: str) -> None:
        self._btn_start.setEnabled(True)
        self._btn_cancel.setEnabled(True)
        if ok:
            QMessageBox.information(self, "Succès", f"✅ Installation terminée\n\n{msg}")
            self._status.setText("Installation terminée ✅")
        else:
            QMessageBox.critical(self, "Échec", f"❌ Échec\n\n{msg}")

    def _on_error(self, err: str) -> None:
        self._btn_start.setEnabled(True)
        self._btn_cancel.setEnabled(True)
        QMessageBox.critical(self, "Erreur", f"❌ {err}")
        self._status.setText("Erreur — voir détail")


def main():
    logging.basicConfig(level=logging.INFO)
    app = QApplication.instance() or QApplication(sys.argv)
    w = InstallerWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()