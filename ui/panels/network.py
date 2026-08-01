"""ui/panels/network.py — NetworkPanel : scan LAN + diagnostic + nœuds cluster.

Migré depuis gaia_opal_panels.py. IPs/ports via gaia_common.cfg (norme Gaia :
aucune IP/port en dur). Topologie RJ45 direct : PC Puissance + Mini-PC.
"""
import subprocess
import threading
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit
)
from PyQt6.QtCore import Qt, QTimer

from ui.themes import get_t
from ui.panels.base import PanelBase
import gaia_common as gc


def _node_ips():
    """IPs des nœuds via config (défauts = topologie RJ45 direct actuelle)."""
    pc = gc.cfg("node_pc_ip", "10.0.0.1")
    mini = gc.cfg("node_minipc_ip", "10.0.0.2")
    return [("PC Puissance", pc), ("Mini-PC Tête", mini)]


def _ollama_url():
    base = gc.cfg("ollama_base", "http://127.0.0.1:11434")
    return f"{base.rstrip('/')}/api/tags"


class NetworkPanel(PanelBase):
    """Panneau réseau : scan LAN, diagnostic, nœuds cluster"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("network")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        t = get_t()
        title = QLabel("🌐  Réseau & Cluster Gaia")
        title.setStyleSheet(f"font-size:14px; font-weight:600; color:{t['accent']};")
        layout.addWidget(title)

        # Nœuds cluster
        nodes_row = QHBoxLayout()
        self.node_cards = {}
        for name, ip in _node_ips():
            card = QFrame()
            card.setFixedSize(180, 90)
            card.setStyleSheet(f"QFrame {{ background:{t['panel']}; border:1px solid {t['line']}; border-radius:8px; }}")
            cl = QVBoxLayout(card)
            lbl_name = QLabel(name)
            lbl_name.setStyleSheet(f"font-weight:600; color:{t['accent']};")
            lbl_ip = QLabel(ip)
            lbl_ip.setObjectName("dim")
            lbl_status = QLabel("●")
            lbl_status.setStyleSheet(f"font-size:18px; color:{t['dim']};")
            cl.addWidget(lbl_name, alignment=Qt.AlignmentFlag.AlignCenter)
            cl.addWidget(lbl_ip, alignment=Qt.AlignmentFlag.AlignCenter)
            cl.addWidget(lbl_status, alignment=Qt.AlignmentFlag.AlignCenter)
            nodes_row.addWidget(card)
            self.node_cards[name] = {"ip": ip, "status_lbl": lbl_status}
        nodes_row.addStretch()
        layout.addLayout(nodes_row)

        # Actions
        act_row = QHBoxLayout()
        self.btn_scan = QPushButton("🔍 SCAN LAN")
        self.btn_scan.setObjectName("primary")
        self.btn_ping_all = QPushButton("📡 PING ALL")
        self.btn_ollama = QPushButton("🤖 TEST OLLAMA")
        act_row.addWidget(self.btn_scan)
        act_row.addWidget(self.btn_ping_all)
        act_row.addWidget(self.btn_ollama)
        act_row.addStretch()
        layout.addLayout(act_row)

        # Résultats
        self.results = QTextEdit()
        self.results.setReadOnly(True)
        self.results.setStyleSheet(f"""
            QTextEdit {{ background:{t['panel2']}; color:{t['ink']};
                border:1px solid {t['line']}; border-radius:6px; padding:8px;
                font-family:'Consolas',monospace; font-size:11px; }}
        """)
        layout.addWidget(QLabel("📋 Résultats :"))
        layout.addWidget(self.results, 1)

        # Connexions
        self.btn_scan.clicked.connect(self.scan_lan)
        self.btn_ping_all.clicked.connect(self.ping_all)
        self.btn_ollama.clicked.connect(self.test_ollama)

        # Timer auto-ping
        self._timer = QTimer(self)
        self._timer.timeout.connect(self.ping_all)
        self._timer.start(30000)
        self.ping_all()

    def ping_all(self):
        def _do():
            out = []
            for name, info in self.node_cards.items():
                ip = info["ip"]
                try:
                    r = subprocess.run(["ping", "-n", "1", "-w", "800", ip],
                                       capture_output=True, timeout=2)
                    online = r.returncode == 0
                    color = get_t()['green'] if online else get_t()['red']
                    status = "ONLINE" if online else "OFFLINE"
                    QTimer.singleShot(0, lambda n=name, c=color, s=status:
                                      self._update_node(n, c, s))
                    out.append(f"{name} ({ip}): {status}")
                except Exception as e:
                    out.append(f"{name} ({ip}): ERREUR {e}")
            txt = "\n".join(out)
            QTimer.singleShot(0, lambda t=txt: self.results.setPlainText(t))
        threading.Thread(target=_do, daemon=True).start()

    def _update_node(self, name, color, status):
        info = self.node_cards.get(name)
        if info:
            info["status_lbl"].setStyleSheet(f"font-size:18px; color:{color};")
            info["status_lbl"].setToolTip(status)

    def scan_lan(self):
        self.results.setPlainText("Scan LAN en cours...")
        def _do():
            try:
                r = subprocess.run(["arp", "-a"], capture_output=True, text=True, timeout=5)
                txt = r.stdout or "Aucun résultat"
            except Exception as e:
                txt = f"Erreur: {e}"
            QTimer.singleShot(0, lambda t=txt: self.results.setPlainText(t))
        threading.Thread(target=_do, daemon=True).start()

    def test_ollama(self):
        self.results.setPlainText("Test Ollama...")
        def _do():
            try:
                import requests
                r = requests.get(_ollama_url(), timeout=5)
                if r.status_code == 200:
                    models = [m['name'] for m in r.json().get('models', [])]
                    txt = f"✅ Ollama OK ({len(models)} modèles)\n" + "\n".join(models[:10])
                else:
                    txt = f"❌ HTTP {r.status_code}"
            except Exception as e:
                txt = f"❌ Erreur: {e}"
            QTimer.singleShot(0, lambda t=txt: self.results.setPlainText(t))
        threading.Thread(target=_do, daemon=True).start()

    def closeEvent(self, ev):
        self._timer.stop()
        super().closeEvent(ev)
