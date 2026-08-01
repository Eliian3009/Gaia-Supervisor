"""ui/panels/terminal.py — TerminalPanel : shell intégré (PowerShell / bash / cmd).

Migré depuis gaia_opal_panels.py. Hérite PanelBase (norme ui/).
"""
import subprocess
import threading
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit, QTextEdit, QComboBox
)
from PyQt6.QtCore import Qt, QTimer

from ui.themes import get_t
from ui.panels.base import PanelBase


class TerminalPanel(PanelBase):
    """Terminal intégré (PowerShell / bash / cmd)"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("terminal")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)

        t = get_t()
        # Toolbar
        bar = QHBoxLayout()
        self.shell_sel = QComboBox()
        self.shell_sel.addItems(["PowerShell 5.1", "bash (Git)", "cmd.exe"])
        self.btn_clear = QPushButton("🗑 CLEAR")
        self.btn_send = QPushButton("▶ ENVOYER")
        self.btn_send.setObjectName("primary")
        self.input = QLineEdit()
        self.input.setPlaceholderText("Commande... (Entrée pour exécuter)")
        bar.addWidget(QLabel("Shell:"))
        bar.addWidget(self.shell_sel)
        bar.addWidget(self.input, 1)
        bar.addWidget(self.btn_send)
        bar.addWidget(self.btn_clear)
        layout.addLayout(bar)

        # Output
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setStyleSheet(f"""
            QTextEdit {{ background:#050505; color:#5fd38a;
                border:1px solid {t['line']}; border-radius:6px; padding:8px;
                font-family:'Consolas','Courier New',monospace; font-size:12px; }}
        """)
        layout.addWidget(self.output, 1)

        self.proc = None
        self._start_shell()

        self.btn_send.clicked.connect(self.send_cmd)
        self.btn_clear.clicked.connect(lambda: self.output.clear())
        self.input.returnPressed.connect(self.send_cmd)
        self.shell_sel.currentIndexChanged.connect(self._start_shell)

    def _start_shell(self):
        if self.proc:
            try:
                self.proc.terminate()
            except Exception:
                pass
        shell = self.shell_sel.currentText()
        if "PowerShell" in shell:
            self.proc = subprocess.Popen(["powershell.exe", "-NoLogo", "-NoExit", "-Command", "-"],
                                         stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                         stderr=subprocess.STDOUT)
        elif "bash" in shell:
            self.proc = subprocess.Popen(["bash.exe", "-i"],
                                         stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                         stderr=subprocess.STDOUT)
        else:
            self.proc = subprocess.Popen(["cmd.exe"],
                                         stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                         stderr=subprocess.STDOUT)
        self._read_loop()

    def _read_loop(self):
        def _do():
            # Lecture BINAIRE (PowerShell sort en cp850/cp1252, pas utf-8)
            while self.proc and self.proc.poll() is None:
                raw = self.proc.stdout.readline()
                if not raw:
                    break
                line = raw.decode("utf-8", errors="replace").rstrip()
                QTimer.singleShot(0, lambda l=line: self.output.append(l))
        threading.Thread(target=_do, daemon=True).start()

    def send_cmd(self):
        cmd = self.input.text().strip()
        if cmd and self.proc:
            self.proc.stdin.write(cmd + "\n")
            self.proc.stdin.flush()
            self.output.append(f"> {cmd}")
            self.input.clear()

    def closeEvent(self, ev):
        if self.proc:
            try:
                self.proc.terminate()
            except Exception:
                pass
        super().closeEvent(ev)
