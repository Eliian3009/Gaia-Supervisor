"""Gaia-Supervisor — Application de bureau AUTONOME (.exe via PyInstaller).

.. deprecated:: v1.0.0-opal
   Entry point historique (HUD cube + onglets + serveur web embarqué).
   Remplacé par ``gaia_opal.py`` (21 apps, sans web :8001 par défaut).
   Suppression prévue en v1.1 — voir ``legacy/README.md``.

UI native PyQt6 (zéro navigateur), thème brun sombre, offline.
Reutilise 100% de la logique existante :
  - demarre supervisor.py (serveur FastAPI) en thread local
  - consomme ses endpoints REST (/api/*, /video_feed MJPEG)
  - modules : health_dash, domotic, memory_store, network_devices, etc.

Architecture :
  GaiaApp(QMainWindow)
    └─ GaiaServerThread  -> uvicorn supervisor:app sur 127.0.0.1:8001
    └─ tabs : Supervision | Domotique | Memoire | Reseau | Sante
    └─ VideoWidget : lit /video_feed (MJPEG) via QNetworkAccessManager

Trust=0 : aucune donnée externe exec/eval ; inputs valides par regex.
"""
import bootstrap  # reorg: injecte core/ + modules/ dans sys.path (doit etre 1er)
import core.env_guard as env_guard  # M0: garde-fou cv2 4.9 / fuite PYTHONPATH (avant cv2)
env_guard.ensure_gaia_runtime()
import os, sys, json, time, threading, urllib.request, urllib.error, warnings
from pathlib import Path

warnings.warn(
    "gaia_app.py est déprécié depuis v1.0.0-opal — utiliser gaia_opal.py",
    DeprecationWarning,
    stacklevel=2,
)

# --- chemins ---
HERE = Path(__file__).resolve().parent
import gaia_common as gc  # NORME: source unique de config
BASE_GAIA = gc.GAIA_BASE
from ui_cube import PanelCube  # UI cinematique cube (simulation proto_12)
# cv2 (opencv) est exclu du bundle PyInstaller one-folder pour accelerer le
# build ; il est copie a cote du .exe au deploiement (D:\Gaia\bin\lib).
# En mode one-file (cv2 deja bundlé), on NE DOIT PAS ajouter ce dossier a
# sys.path (sinon numpy/cv2 externe casse le bundle). On ajoute bin\lib
# uniquement si cv2 n'est pas deja importable depuis le bundle.
_BINLIB = BASE_GAIA / "bin" / "lib"
# NOTE: cv2 (opencv) n'est plus importe au niveau module (crash numpy 2.x dans
# le venv D:\Gaia\.venv). Les modules qui en ont besoin font un lazy import
# localise dans leur fonction. Pas d'usage de cv2 dans gaia_app.py本身.
ICON = BASE_GAIA / "assets" / "gaia.ico"
HOST, PORT = "127.0.0.1", 8001
BASE_URL = f"http://{HOST}:{PORT}"

# --- PyQt6 ---
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QTabWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QTextEdit, QPlainTextEdit, QFrame,
    QSystemTrayIcon, QMenu, QMessageBox, QSizePolicy, QScrollArea,
    QListWidget, QListWidgetItem
)
from PyQt6.QtGui import QIcon, QPixmap, QImage, QAction, QFont, QColor, QPalette, QPainter
from PyQt6.QtCore import Qt, QUrl, QByteArray, QThread, pyqtSignal, QSize, QTimer
from PyQt6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply

# ---------------------------------------------------------------------------
# 1) SERVEUR (reutilise supervisor.py)
# ---------------------------------------------------------------------------
class GaiaServerThread(QThread):
    started = pyqtSignal(bool, str)
    def __init__(self):
        super().__init__(); self._proc = None
    def run(self):
        try:
            import uvicorn
            import supervisor  # charger le module (effets de bord: imports options)
            # evite le reload (sinon double process)
            config = uvicorn.Config(
                supervisor.app, host=HOST, port=PORT,
                log_level="warning", reload=False, log_config=None
            )
            self._server = uvicorn.Server(config)
            self.started.emit(True, "serveur OK")
            self._server.run()
        except Exception as e:
            self.started.emit(False, str(e)[:160])
    def stop(self):
        try:
            if getattr(self, "_server", None):
                self._server.should_exit = True
        except Exception:
            pass

# ---------------------------------------------------------------------------
# 2) HELPERS HTTP
# ---------------------------------------------------------------------------
def api_get(path, timeout=8):
    try:
        with urllib.request.urlopen(BASE_URL + path, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except Exception as e:
        return {"error": str(e)[:120]}

def api_post(path, data=None, timeout=10):
    try:
        req = urllib.request.Request(
            BASE_URL + path,
            data=json.dumps(data or {}).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except Exception as e:
        return {"error": str(e)[:120]}

# ---------------------------------------------------------------------------
# 3) THÈME BRUN SOMBRE (cohérent avec l'UI web existante)
# ---------------------------------------------------------------------------
BG      = "#120e0c"
PANEL   = "#1c1714"
PANEL2  = "#241d18"
LINE    = "#3a2f27"
INK     = "#e3d5c6"
MUTED   = "#9c8b7a"
ACCENT  = "#cf9a6a"
ACCENT2 = "#ff8c1e"
OKC     = "#7fae6b"
WARN    = "#d9a441"
BADC    = "#cf6b5a"

def apply_theme(app):
    app.setStyle("Fusion")
    p = QPalette()
    p.setColor(QPalette.ColorRole.Window, QColor(BG))
    p.setColor(QPalette.ColorRole.WindowText, QColor(INK))
    p.setColor(QPalette.ColorRole.Base, QColor(PANEL))
    p.setColor(QPalette.ColorRole.AlternateBase, QColor(PANEL2))
    p.setColor(QPalette.ColorRole.Text, QColor(INK))
    p.setColor(QPalette.ColorRole.Button, QColor(PANEL2))
    p.setColor(QPalette.ColorRole.ButtonText, QColor(INK))
    p.setColor(QPalette.ColorRole.Highlight, QColor(ACCENT))
    p.setColor(QPalette.ColorRole.HighlightedText, QColor(BG))
    p.setColor(QPalette.ColorRole.Link, QColor(ACCENT))
    p.setColor(QPalette.ColorRole.ToolTipBase, QColor(PANEL2))
    p.setColor(QPalette.ColorRole.ToolTipText, QColor(INK))
    app.setPalette(p)
    app.setStyleSheet(f"""
        QWidget {{ background:{BG}; color:{INK}; font-family:'Segoe UI',sans-serif; }}
        QLabel#title {{ font-size:18px; font-weight:600; color:{ACCENT}; }}
        QLabel#muted {{ color:{MUTED}; font-size:12px; }}
        QFrame#card {{ background:{PANEL}; border:1px solid {LINE}; border-radius:10px; }}
        QPushButton {{ background:{PANEL2}; color:{INK}; border:1px solid {LINE};
                      border-radius:7px; padding:7px 12px; font-size:13px; }}
        QPushButton:hover {{ background:{LINE}; border-color:{ACCENT}; }}
        QPushButton#primary {{ background:{ACCENT}; color:{BG}; font-weight:600; border:none; }}
        QPushButton#primary:hover {{ background:{ACCENT2}; }}
        QLineEdit, QTextEdit, QPlainTextEdit {{ background:{PANEL2}; color:{INK};
                      border:1px solid {LINE}; border-radius:7px; padding:6px 9px; }}
        QTabWidget::pane {{ border:1px solid {LINE}; border-radius:10px; top:6px; }}
        QTabBar::tab {{ background:{PANEL}; color:{MUTED}; padding:8px 16px;
                        border-top-left-radius:7px; border-top-right-radius:7px; }}
        QTabBar::tab:selected {{ background:{PANEL2}; color:{ACCENT}; }}
        QScrollArea {{ border:none; }}
        QScrollBar:vertical {{ width:9px; background:{BG}; }}
        QScrollBar::handle:vertical {{ background:{LINE}; border-radius:5px; }}
    """)

# ---------------------------------------------------------------------------
# 4) WIDGET VIDÉO (MJPEG /video_feed via QNetworkAccessManager)
# ---------------------------------------------------------------------------
class VideoWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 240)
        self._pix = QPixmap()
        self._manager = QNetworkAccessManager(self)
        self._manager.finished.connect(self._on_data)
        self._buf = QByteArray()
        self._boundary = b"--frame"
        self._req = None

    def start(self):
        self._buf.clear()
        req = QNetworkRequest(QUrl(f"{BASE_URL}/video_feed"))
        self._req = self._manager.get(req)

    def stop(self):
        if self._req:
            self._req.abort(); self._req = None

    def _on_data(self, reply):
        if reply.error() != QNetworkReply.NetworkError.NoError:
            # reconnexion différée
            QTimer.singleShot(1500, self.start); return
        self._buf.append(reply.readAll())
        # découpe des frames JPEG (--frame ... \r\n\r\n <jpeg> \r\n)
        data = bytes(self._buf)
        idx = data.find(b"\xff\xd8\xff")
        end = data.find(b"\xff\xd9")
        if idx != -1 and end != -1 and end > idx:
            jpg = data[idx:end+2]
            self._buf = QByteArray(data[end+2:])
            img = QImage.fromData(QByteArray(jpg), "JPEG")
            if not img.isNull():
                self._pix = QPixmap.fromImage(img)
                self.update()
        QTimer.singleShot(30, self.start)  # boucle MJPEG

    def paintEvent(self, ev):
        from PyQt6.QtGui import QPainter
        painter = QPainter(self)
        if not self._pix.isNull():
            scaled = self._pix.scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio,
                                      Qt.TransformationMode.SmoothTransformation)
            x = (self.width() - scaled.width()) // 2
            y = (self.height() - scaled.height()) // 2
            painter.drawPixmap(x, y, scaled)
        else:
            painter.setPen(QColor(MUTED))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "📷 caméra…")
        painter.end()

# ---------------------------------------------------------------------------
# 5) PANNEAUX (onglets)
# ---------------------------------------------------------------------------
class PanelSupervision(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        # statut global
        self.status_lbl = QLabel("⏳ démarrage…"); self.status_lbl.setObjectName("title")
        lay.addWidget(self.status_lbl)
        self.score_lbl = QLabel(""); self.score_lbl.setObjectName("muted")
        lay.addWidget(self.score_lbl)
        # vidéo + ON/OFF
        card = QFrame(); card.setObjectName("card"); cl = QVBoxLayout(card)
        hl = QHBoxLayout()
        hl.addWidget(QLabel("🎥 Supervision caméra"))
        self.btn_cam = QPushButton("▶ Démarrer"); self.btn_cam.setObjectName("primary")
        self.btn_cam.clicked.connect(self.toggle_cam)
        hl.addStretch(); hl.addWidget(self.btn_cam)
        cl.addLayout(hl)
        self.video = VideoWidget(); cl.addWidget(self.video)
        lay.addWidget(card)
        # chat écrit + micro
        chat = QFrame(); chat.setObjectName("card"); ccl = QVBoxLayout(chat)
        ccl.addWidget(QLabel("💬 Dialogue avec Gaia (écrit / oral)"))
        self.chat_out = QPlainTextEdit(); self.chat_out.setReadOnly(True); self.chat_out.setMaximumHeight(120)
        ccl.addWidget(self.chat_out)
        row = QHBoxLayout()
        self.chat_in = QLineEdit(); self.chat_in.setPlaceholderText("écris à Gaia… (Entrée pour envoyer)")
        self.chat_in.returnPressed.connect(self.send_chat)
        row.addWidget(self.chat_in)
        self.btn_send = QPushButton("➤ Envoyer"); self.btn_send.setObjectName("primary")
        self.btn_send.clicked.connect(self.send_chat)
        row.addWidget(self.btn_send)
        self.btn_mic = QPushButton("🎤 Parler")
        self.btn_mic.clicked.connect(self.toggle_mic)
        row.addWidget(self.btn_mic)
        ccl.addLayout(row)
        lay.addWidget(chat)
        # dernier événement
        self.evt = QPlainTextEdit(); self.evt.setReadOnly(True); self.evt.setMaximumHeight(80)
        lay.addWidget(QLabel("📜 Activité"))
        lay.addWidget(self.evt)
        lay.addStretch()
        self._cam_on = False
        self._mic_on = False
        self._timer = QTimer(self); self._timer.timeout.connect(self.refresh)
        self._timer.start(4000)

    def toggle_cam(self):
        if self._cam_on:
            self.video.stop(); self._cam_on = False; self.btn_cam.setText("▶ Démarrer")
        else:
            self.video.start(); self._cam_on = True; self.btn_cam.setText("⏸ Arrêter")

    def send_chat(self):
        msg = self.chat_in.text().strip()
        if not msg:
            return
        self.chat_out.appendPlainText(f"Toi: {msg}")
        self.chat_in.clear()
        r = api_post("/api/chat", {"message": msg})
        if "reply" in r:
            self.chat_out.appendPlainText(f"Gaia: {r['reply']}")
        elif "error" in r:
            self.chat_out.appendPlainText(f"Gaia: (erreur: {r['error'][:80]})")
        else:
            self.chat_out.appendPlainText("Gaia: (pas de réponse)")

    def toggle_mic(self):
        if self._mic_on:
            api_post("/api/voice/stop"); self._mic_on = False
            self.btn_mic.setText("🎤 Parler"); self.chat_out.appendPlainText("— micro arrêté —")
            return
        r = api_post("/api/voice/start")
        if "error" in r:
            self.chat_out.appendPlainText(f"(micro: {r['error'][:80]})"); return
        self._mic_on = True; self.btn_mic.setText("🔴 Écoute…")
        self.chat_out.appendPlainText("— Gaia t'écoute… —")
        # poll transcript
        self._poll = QTimer(self); self._poll.timeout.connect(self._poll_transcript)
        self._poll.start(1500)

    def _poll_transcript(self):
        d = api_get("/api/voice/transcript")
        if d.get("reply"):
            self.chat_out.appendPlainText(f"Gaia: {d['reply']}")
            api_post("/api/voice/stop"); self._mic_on = False
            self.btn_mic.setText("🎤 Parler"); self._poll.stop()
        elif d.get("transcript"):
            self.chat_out.appendPlainText(f"Toi: {d['transcript']}")

    def on_server(self, ok):
        if ok:
            self.video.start(); self._cam_on = True; self.btn_cam.setText("⏸ Arrêter")
            self.refresh()
        else:
            self.status_lbl.setText("❌ serveur indisponible")

    def refresh(self):
        d = api_get("/api/status/full")
        if "error" in d:
            self.status_lbl.setText("⚠️ " + str(d["error"])[:60]); return
        score = d.get("score", 0); etat = d.get("etat", "?")
        col = OKC if etat == "nominal" else (WARN if etat == "degrade" else BADC)
        self.status_lbl.setText(f"💚 Gaia — {etat.upper()}")
        self.status_lbl.setStyleSheet(f"color:{col};")
        self.score_lbl.setText(f"Score santé : {score}/100")
        lines = []
        for k, v in (d.get("systems") or {}).items():
            st = v.get("ok") if "ok" in v else v.get("configured")
            lines.append(f"• {k}: {'✓' if st else '✗'}")
        self.evt.setPlainText("\n".join(lines))


class PanelDomotic(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        card = QFrame(); card.setObjectName("card"); cl = QVBoxLayout(card)
        cl.addWidget(QLabel("🏠 Domotique (M5)"))
        cl.addWidget(QLabel("Contrôleur Home Assistant si configuré dans D:\\Gaia\\config\\domotic.json, sinon mode hors-ligne."))
        row = QHBoxLayout()
        self.eid = QLineEdit(); self.eid.setPlaceholderText("entity_id (ex: light.salon)")
        self.state = QLineEdit(); self.state.setPlaceholderText("on/off (vide=bascule)")
        self.state.setMaximumWidth(90)
        row.addWidget(self.eid); row.addWidget(self.state)
        btn = QPushButton("⚡ Appliquer"); btn.setObjectName("primary"); btn.clicked.connect(self.toggle)
        row.addWidget(btn)
        cl.addLayout(row)
        lay.addWidget(card)
        self.out = QPlainTextEdit(); self.out.setReadOnly(True)
        lay.addWidget(QLabel("📤 Résultat"))
        lay.addWidget(self.out)
        self.btn_list = QPushButton("🔎 Lister appareils"); self.btn_list.clicked.connect(self.list_dev)
        lay.addWidget(self.btn_list)
        lay.addStretch()
        self.list_dev()

    def list_dev(self):
        d = api_get("/api/domotic/devices")
        self.out.setPlainText(json.dumps(d, ensure_ascii=False, indent=1)[:2000])

    def toggle(self):
        d = api_post("/api/domotic/toggle",
                    {"entity_id": self.eid.text(), "state": (self.state.text() or None)})
        self.out.setPlainText(json.dumps(d, ensure_ascii=False, indent=1)[:2000])


class PanelMemoire(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        card = QFrame(); card.setObjectName("card"); cl = QVBoxLayout(card)
        cl.addWidget(QLabel("🧠 Mémoire (M6)"))
        self.inp = QLineEdit(); self.inp.setPlaceholderText("nouvelle note à mémoriser…")
        cl.addWidget(self.inp)
        btn = QPushButton("💾 Mémoriser"); btn.setObjectName("primary")
        btn.clicked.connect(self.remember); cl.addWidget(btn)
        lay.addWidget(card)
        self.out = QPlainTextEdit(); self.out.setReadOnly(True)
        lay.addWidget(QLabel("📚 Mémoire actuelle"))
        lay.addWidget(self.out)
        self.btn_list = QPushButton("🔎 Recharger"); self.btn_list.clicked.connect(self.load)
        lay.addWidget(self.btn_list)
        lay.addStretch()
        self.load()

    def load(self):
        try:
            import memory_store as ms
            items = ms.memory_list()
            txt = "\n".join(f"• [{i.get('category','?')}] {i.get('text','')[:80]}" for i in items[-50:])
            self.out.setPlainText(txt or "(vide)")
        except Exception as e:
            self.out.setPlainText("erreur: " + str(e)[:120])

    def remember(self):
        t = self.inp.text().strip()
        if not t:
            return
        try:
            import memory_store as ms
            ms.remember(t, category="note")
            self.inp.clear(); self.load()
        except Exception as e:
            self.out.setPlainText("erreur: " + str(e)[:120])


class PanelReseau(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)

        # --- barre WiFi : etat + connecter/deconnecter + SSID ---
        wcard = QFrame(); wcard.setObjectName("card"); wl = QVBoxLayout(wcard)
        wl.addWidget(QLabel("📶 Contrôle Wi-Fi (carte locale)"))
        wbar = QHBoxLayout()
        self.wstat = QLabel("état: ?"); self.wstat.setObjectName("muted")
        wbar.addWidget(self.wstat)
        self.ssid = QLineEdit(); self.ssid.setPlaceholderText("SSID (profil déjà connu Windows)")
        wbar.addWidget(self.ssid)
        self.btn_conn = QPushButton("🔌 Connecter"); self.btn_conn.setObjectName("primary")
        self.btn_conn.clicked.connect(self.wifi_connect)
        wbar.addWidget(self.btn_conn)
        self.btn_disc = QPushButton("⏏ Déconnecter")
        self.btn_disc.clicked.connect(self.wifi_disconnect)
        wbar.addWidget(self.btn_disc)
        self.btn_sett = QPushButton("⚙ Paramètres")
        self.btn_sett.clicked.connect(self.wifi_settings)
        wbar.addWidget(self.btn_sett)
        wl.addLayout(wbar)
        lay.addWidget(wcard)

        # --- barre action scan intrusif ---
        bar = QHBoxLayout()
        self.btn_scan = QPushButton("🔎 Scan intrusif"); self.btn_scan.setObjectName("primary")
        self.btn_scan.clicked.connect(self.scan_intr)
        bar.addWidget(self.btn_scan)
        self.auto = QPushButton("⚡ Auto: OFF"); self.auto.setCheckable(True)
        self.auto.clicked.connect(self.toggle_auto)
        bar.addWidget(self.auto)
        bar.addStretch()
        self.stat = QLabel(""); self.stat.setObjectName("muted")
        bar.addWidget(self.stat)
        lay.addLayout(bar)

        # liste des appareils connectes (avec bouton Identifier)
        lay.addWidget(QLabel("🖥 Appareils connectés (intrus en rouge) — double-clic pour identifier"))
        self.listw = QListWidget()
        self.listw.itemDoubleClicked.connect(self.identify)
        lay.addWidget(self.listw)

        # whitelist
        card = QFrame(); card.setObjectName("card"); cl = QVBoxLayout(card)
        cl.addWidget(QLabel("✅ Whitelist de confiance (appareils connus)"))
        row = QHBoxLayout()
        self.mac = QLineEdit(); self.mac.setPlaceholderText("MAC à marquer comme connu (ex: AA:BB:CC:DD:EE:FF)")
        row.addWidget(self.mac)
        btn = QPushButton("➕ Marquer connu"); btn.clicked.connect(self.mark)
        row.addWidget(btn)
        cl.addLayout(row)
        lay.addWidget(card)

        self.out = QPlainTextEdit(); self.out.setReadOnly(True)
        lay.addWidget(QLabel("📤 Détail / Identification"))
        lay.addWidget(self.out)

        self._t = QTimer(self); self._t.timeout.connect(self.scan_intr)
        self._w = QTimer(self); self._w.timeout.connect(self.refresh_wifi); self._w.start(3000)
        self.refresh_wifi()

    def refresh_wifi(self):
        if not self.isVisible():
            return
        st = api_get("/api/network/wifi/status")
        if "error" in st:
            self.wstat.setText("état: erreur"); return
        txt = "connecté" if st.get("connected") else "déconnecté"
        ss = f" ({st.get('ssid')} {st.get('signal')}%)" if st.get("ssid") else ""
        self.wstat.setText(f"état: {txt}{ss}")

    def wifi_connect(self):
        ssid = self.ssid.text().strip()
        if not ssid:
            self.out.setPlainText("Entrez un SSID (profil déjà connu sous Windows)."); return
        r = api_post("/api/network/wifi/connect", {"ssid": ssid})
        self.out.setPlainText(json.dumps(r, ensure_ascii=False, indent=1))
        self.refresh_wifi()

    def wifi_disconnect(self):
        r = api_post("/api/network/wifi/disconnect")
        self.out.setPlainText(json.dumps(r, ensure_ascii=False, indent=1))
        self.refresh_wifi()

    def wifi_settings(self):
        try:
            os.startfile("ms-settings:network-wifi")
        except Exception:
            pass

    def toggle_auto(self):
        if self.auto.isChecked():
            self.auto.setText("⚡ Auto: ON (10s)")
            self._t.start(10000); self.scan_intr()
        else:
            self.auto.setText("⚡ Auto: OFF")
            self._t.stop()

    def scan_intr(self):
        if not self.isVisible():
            return
        d = api_post("/api/network/intrusion")
        if "error" in d:
            self.stat.setText("erreur: " + str(d["error"])[:80]); return
        self.stat.setText(f"Connectés: {d['total_connected']} | Connus: {d['known_count']} | ⚠ Inconnus: {d['unknown_count']}")
        self.listw.clear()
        for c in d.get("connected", []):
            intrus = c["mac"] in {x["mac"] for x in d.get("intrusions", [])}
            mark = "⚠ INTRUS" if intrus else "  ok"
            it = QListWidgetItem(f"{mark}  {c['ip']:15}  {c['mac']}")
            if intrus:
                it.setForeground(QColor("#d65a31"))
            it.setData(1, c["ip"])  # IP stockee pour identify
            self.listw.addItem(it)

    def identify(self, item):
        ip = item.data(1)
        if not ip:
            return
        r = api_post("/api/network/identify", {"ip": ip})
        self.out.setPlainText(json.dumps(r, ensure_ascii=False, indent=1))

    def mark(self):
        mac = self.mac.text().strip()
        if not mac:
            return
        r = api_post("/api/network/known", {"mac": mac})
        self.out.setPlainText(json.dumps(r, ensure_ascii=False, indent=1))
        self.mac.clear()
        self.scan_intr()


class PanelAgenda(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        card = QFrame(); card.setObjectName("card"); cl = QVBoxLayout(card)
        cl.addWidget(QLabel("📅 Agenda (gestion manuelle + ajouts Gaia)"))
        row = QHBoxLayout()
        self.heure = QLineEdit(); self.heure.setPlaceholderText("HH:MM"); self.heure.setMaximumWidth(70)
        self.cat = QLineEdit(); self.cat.setPlaceholderText("catégorie (travail/perso/urgent)"); self.cat.setMaximumWidth(170)
        self.prio = QLineEdit(); self.prio.setPlaceholderText("prio 1-3"); self.prio.setMaximumWidth(60)
        row.addWidget(self.heure); row.addWidget(self.cat); row.addWidget(self.prio)
        cl.addLayout(row)
        self.texte = QLineEdit(); self.texte.setPlaceholderText("nouvelle entrée… (Entrée pour ajouter)")
        self.texte.returnPressed.connect(self.add)
        cl.addWidget(self.texte)
        btn = QPushButton("➕ Ajouter"); btn.setObjectName("primary"); btn.clicked.connect(self.add)
        cl.addWidget(btn)
        lay.addWidget(card)
        self.listw = QListWidget()
        lay.addWidget(QLabel("📋 Entrées (double-clic = fait/non-fait, Suppr = supprimer)"))
        lay.addWidget(self.listw)
        self.listw.itemDoubleClicked.connect(self.toggle)
        self._t = QTimer(self); self._t.timeout.connect(self.load); self._t.start(5000)
        self.load()

    def add(self):
        t = self.texte.text().strip()
        if not t:
            return
        cat = self.cat.text().strip() or "perso"
        prio = self.prio.text().strip() or "2"
        h = self.heure.text().strip() or None
        r = api_post("/api/agenda", {"texte": t, "heure": h, "categorie": cat, "priorite": prio})
        if "error" in r:
            self.texte.setText(""); return
        self.texte.clear(); self.heure.clear(); self.load()

    def load(self):
        if not self.isVisible():
            return
        d = api_get("/api/agenda")
        self.listw.clear()
        for a in (d.get("agenda") or []):
            mark = "✓" if a.get("fait") else "•"
            txt = f"{mark} {a.get('heure') or '--:--'} [{a.get('categorie','')}] (p{a.get('priorite',2)}) {a.get('texte','')[:60]}"
            it = QListWidgetItem(txt)
            if a.get("fait"):
                it.setForeground(QColor(OKC))
            it.setData(1, a.get("id"))
            self.listw.addItem(it)

    def toggle(self, item):
        aid = item.data(1)
        if aid is None:
            return
        api_post("/api/agenda/toggle", {"id": aid}); self.load()

    def keyPressEvent(self, ev):
        if ev.key() == Qt.Key.Key_Delete and self.listw.currentItem():
            aid = self.listw.currentItem().data(1)
            if aid is not None:
                api_post("/api/agenda/del", {"id": aid}); self.load()
        super().keyPressEvent(ev)


class PanelCourriel(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        card = QFrame(); card.setObjectName("card"); cl = QVBoxLayout(card)
        cl.addWidget(QLabel("✉ Courriel (app password chiffré, contrôle total)"))
        row = QHBoxLayout()
        self.email = QLineEdit(); self.email.setPlaceholderText("ton@gmail.com")
        self.pw = QLineEdit(); self.pw.setEchoMode(QLineEdit.EchoMode.Password)
        self.pw.setPlaceholderText("app password 16 car."); self.pw.setMaximumWidth(150)
        row.addWidget(self.email); row.addWidget(self.pw)
        btn = QPushButton("🔒 Tester & enregistrer"); btn.setObjectName("primary")
        btn.clicked.connect(self.setup); row.addWidget(btn)
        cl.addLayout(row)
        # connexion par QR (OAuth Google/Microsoft)
        qr_row = QHBoxLayout()
        self.btn_qg = QPushButton("🔳 QR Google"); self.btn_qg.clicked.connect(lambda: self.oauth_start("google"))
        self.btn_qm = QPushButton("🔳 QR Microsoft"); self.btn_qm.clicked.connect(lambda: self.oauth_start("microsoft"))
        qr_row.addWidget(self.btn_qg); qr_row.addWidget(self.btn_qm)
        cl.addLayout(qr_row)
        self.qr_lbl = QLabel(); self.qr_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter); self.qr_lbl.setMinimumSize(180, 180)
        cl.addWidget(self.qr_lbl)
        self.stat = QLabel(""); self.stat.setObjectName("muted"); cl.addWidget(self.stat)
        lay.addWidget(card)
        # composer
        comp = QFrame(); comp.setObjectName("card"); ccl = QVBoxLayout(comp)
        ccl.addWidget(QLabel("✍ Composer (brouillon -> validation)"))
        self.to = QLineEdit(); self.to.setPlaceholderText("destinataire@exemple.com")
        self.subj = QLineEdit(); self.subj.setPlaceholderText("sujet")
        self.body = QPlainTextEdit(); self.body.setPlaceholderText("message…"); self.body.setMaximumHeight(80)
        ccl.addWidget(self.to); ccl.addWidget(self.subj); ccl.addWidget(self.body)
        brow = QHBoxLayout()
        self.btn_draft = QPushButton("📝 Préparer"); self.btn_draft.setObjectName("primary")
        self.btn_draft.clicked.connect(self.draft); brow.addWidget(self.btn_draft)
        self.btn_send = QPushButton("📤 Confirmer envoi"); self.btn_send.setEnabled(False)
        self.btn_send.clicked.connect(self.send); brow.addWidget(self.btn_send)
        self.btn_cancel = QPushButton("✖ Annuler"); self.btn_cancel.clicked.connect(self.cancel)
        brow.addWidget(self.btn_cancel)
        ccl.addLayout(brow)
        lay.addWidget(comp)
        # liste
        lay.addWidget(QLabel("📥 Boîte de réception"))
        self.listw = QListWidget(); lay.addWidget(self.listw)
        self._t = QTimer(self); self._t.timeout.connect(self.list); self._t.start(10000)
        self.list()

    def setup(self):
        r = api_post("/api/email/setup", {"email": self.email.text().strip(),
                                          "app_password": self.pw.text()})
        if r.get("ok"):
            self.stat.setText("✓ configuré (" + r.get("email", "") + ")"); self.pw.clear(); self.list()
        else:
            self.stat.setText("échec: " + str(r.get("error", ""))[:80])

    def oauth_start(self, provider):
        from PyQt6.QtGui import QPixmap
        r = api_post("/api/oauth/start", {"provider": provider})
        if not r.get("ok"):
            self.stat.setText("OAuth: " + str(r.get("error", ""))[:100]); return
        # affiche QR
        uri = r.get("qr", "")
        if uri.startswith("data:image/png;base64,"):
            b64 = uri.split(",", 1)[1]
            pix = QPixmap()
            pix.loadFromData(QByteArray.fromBase64(b64.encode()), "PNG")
            self.qr_lbl.setPixmap(pix)
        self.stat.setText(f"Scanne avec ton tel ({provider}) puis autorise — code: {r.get('user_code','')}")
        self._oauth_state = r.get("state")
        self._oauth_timer = QTimer(self); self._oauth_timer.timeout.connect(
            lambda: self.oauth_poll(provider)); self._oauth_timer.start(4000)

    def oauth_poll(self, provider):
        if not getattr(self, "_oauth_state", None):
            return
        r = api_post("/api/oauth/poll", {"state": self._oauth_state})
        if r.get("authorized"):
            self._oauth_timer.stop()
            self.qr_lbl.clear()
            self.stat.setText(f"✓ connecté via {provider} (token chiffré)")
            self.list()
        elif r.get("ok") is False:
            self._oauth_timer.stop()
            self.stat.setText("OAuth échoué: " + str(r.get("error", ""))[:80])

    def list(self):
        if not self.isVisible():
            return
        d = api_get("/api/email/list?limit=15")
        self.listw.clear()
        for m in (d.get("messages") or []):
            self.listw.addItem(f"• {m.get('subject','')[:50]}  —  {m.get('from','')[:30]}")

    def draft(self):
        r = api_post("/api/email/draft", {"to": self.to.text().strip(),
                                          "subject": self.subj.text().strip(),
                                          "body": self.body.toPlainText()})
        if r.get("ok"):
            self._draft = r.get("draft_id"); self.btn_send.setEnabled(True)
            self.stat.setText("Brouillon prêt — confirme pour envoyer")
        else:
            self.stat.setText("erreur: " + str(r.get("error", ""))[:80])

    def send(self):
        if not getattr(self, "_draft", None):
            return
        r = api_post("/api/email/send", {"draft_id": self._draft})
        self.btn_send.setEnabled(False)
        if r.get("ok"):
            self.stat.setText("✓ envoyé à " + r.get("sent_to", "")); self.body.clear()
        else:
            self.stat.setText("échec: " + str(r.get("error", ""))[:80])

    def cancel(self):
        if getattr(self, "_draft", None):
            api_post("/api/email/cancel", {"draft_id": self._draft})
        self._draft = None; self.btn_send.setEnabled(False); self.stat.setText("brouillon annulé")


class PanelSante(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        self.title = QLabel("💚 Santé Gaia"); self.title.setObjectName("title")
        lay.addWidget(self.title)
        self.out = QPlainTextEdit(); self.out.setReadOnly(True)
        lay.addWidget(self.out)
        self.face_lbl = QLabel("👤 Personne reconnue : —")
        self.face_lbl.setObjectName("sub")
        lay.addWidget(self.face_lbl)
        btn = QPushButton("🔎 Actualiser"); btn.clicked.connect(self.refresh)
        lay.addWidget(btn)
        lay.addStretch()
        self.refresh()
        self._t = QTimer(self); self._t.timeout.connect(self.refresh); self._t.start(8000)
        self._ft = QTimer(self); self._ft.timeout.connect(self._refresh_face); self._ft.start(5000)

    def refresh(self):
        if not self.isVisible():
            return
        d = api_get("/api/status/full")
        if "error" in d:
            self.out.setPlainText(str(d)); return
        lines = [f"SCORE {d.get('score')}/100 — {d.get('etat','?').upper()}", ""]
        for k, v in (d.get("systems") or {}).items():
            if "ok" in v:
                lines.append(f"• {k}: {'✓' if v['ok'] else '✗'}")
            elif "configured" in v:
                lines.append(f"• {k}: {'⚙ configuré' if v['configured'] else '○ hors-ligne'}")
            else:
                lines.append(f"• {k}: {v}")
        self.out.setPlainText("\n".join(lines))

    def _refresh_face(self):
        if not self.isVisible():
            return
        d = api_get("/api/faces")
        faces = (d.get("faces") or []) if "error" not in d else []
        if faces:
            names = ", ".join(f"{f.get('name','?')} ({f.get('score',0):.2f})" for f in faces)
            self.face_lbl.setText("👤 Personne reconnue : " + names)
        else:
            self.face_lbl.setText("👤 Personne reconnue : —")


class PanelReves(QWidget):
    """💭 Rêves — Gaia rêve de ses souvenirs (module gaia_dreams, détournement infra).
    Au demarrage: un reve auto est genere. Bouton pour illustrer le reve (image).
    Galerie: historique des reves illustres (PNG dans D:\\Gaia\\memory\\dreams)."""
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        self.title = QLabel("💭 Rêves de Gaia"); self.title.setObjectName("title")
        lay.addWidget(self.title)
        self.out = QPlainTextEdit(); self.out.setReadOnly(True)
        lay.addWidget(self.out)
        self.img = QLabel(); self.img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.img.setMinimumHeight(200); self.img.setText("🖼 (aucune image)")
        lay.addWidget(self.img)
        row = QHBoxLayout()
        self.btn = QPushButton("✨ Rêver"); self.btn.setObjectName("primary")
        self.btn.clicked.connect(self.dream)
        row.addWidget(self.btn)
        self.btn_img = QPushButton("🎨 Illustrer")
        self.btn_img.clicked.connect(self.illustrate)
        row.addWidget(self.btn_img)
        lay.addLayout(row)
        # galerie des reves illustres
        gal = QHBoxLayout()
        self.gal_list = QListWidget(); self.gal_list.setMaximumHeight(120)
        self.gal_list.itemClicked.connect(self._show_gal)
        gal.addWidget(self.gal_list)
        self.btn_gal = QPushButton("📚 Galerie")
        self.btn_gal.clicked.connect(self.load_gallery)
        gal.addWidget(self.btn_gal)
        lay.addLayout(gal)
        lay.addStretch()
        # reve auto au demarrage
        self.dream(auto=True)
        self.load_gallery()


class PanelGithub(QWidget):
    """🔎 GitHub — dépôts, issues, PR (via gh CLI, offline si non dispo)."""
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        self.title = QLabel("🔎 GitHub — Dépôts & Issues")
        self.title.setObjectName("title")
        lay.addWidget(self.title)
        self.out = QPlainTextEdit()
        self.out.setReadOnly(True)
        lay.addWidget(self.out)
        btn = QPushButton("🔄 Rafraîchir")
        btn.clicked.connect(self.refresh)
        lay.addWidget(btn)
        lay.addStretch()
        self.refresh()

    def refresh(self):
        import subprocess, shlex
        try:
            r = subprocess.run(
                ["gh", "repo", "list", "Eliian3009", "--limit", "10",
                 "--json", "name,description,updatedAt,isPrivate"],
                capture_output=True, text=True, timeout=10
            )
            if r.returncode == 0:
                repos = json.loads(r.stdout)
                lines = ["📦 **Dépôts Eliian3009**\\n"]
                for repo in repos:
                    lines.append(f"  • {repo['name']}: {repo.get('description','')[:60]}")
                self.out.setPlainText("\\n".join(lines))
            else:
                self.out.setPlainText("⚠ gh CLI non disponible ou non connecté")
        except Exception as e:
            self.out.setPlainText(f"⚠ Erreur: {e}")


    def load_gallery(self):
        import glob
        self.gal_list.clear()
        for p in sorted(glob.glob(str(Path(gc.GAIA_BASE) / "memory" / "dreams" / "*.png")), reverse=True)[:30]:
            import os
            self.gal_list.addItem(f"{os.path.basename(p)}  ({os.path.getsize(p)//1024} Ko)")

    def _show_gal(self, item):
        import os, glob
        name = item.text().split("  (")[0]
        found = [p for p in glob.glob(str(Path(gc.GAIA_BASE) / "memory" / "dreams" / "*.png")) if os.path.basename(p) == name]
        if not found:
            return
        pix = QPixmap(found[0])
        if not pix.isNull():
            self.img.setPixmap(pix.scaledToWidth(280, Qt.TransformationMode.SmoothTransformation))
        else:
            self.img.setText("🖼 " + name)

    def refresh(self):
        d = api_get("/api/dream")
        if "error" in d:
            self.out.setPlainText(str(d)); return
        txt = d.get("dream") or d.get("text") or ""
        self.out.setPlainText(txt)

    def dream(self, auto: bool = False):
        d = api_post("/api/dream", {"cycle": True})
        if "error" in d:
            self.out.setPlainText(str(d)); return
        self.out.setPlainText(d.get("dream") or d.get("text") or str(d))

    def illustrate(self):
        self.btn_img.setEnabled(False); self.btn_img.setText("⏳ ...")
        d = api_get("/api/dream/image")
        self.btn_img.setEnabled(True); self.btn_img.setText("🎨 Illustrer")
        if "error" in d or not d.get("ok"):
            self.img.setText("⚠ " + str(d.get("error", ""))[:60]); return
        pix = QPixmap(d.get("img", ""))
        if not pix.isNull():
            self.img.setPixmap(pix.scaledToWidth(280, Qt.TransformationMode.SmoothTransformation))
        else:
            self.img.setText("🖼 générée (non affichable)")


class Panel3D(QWidget):
    """🧊 3D — moteur de creation de pieces imprimables pilote par Gaia.
    Prompt texte -> Gaia genere du code CadQuery (sandbox) -> STL (D:\\Gaia\\models)."""
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        self.title = QLabel("🧊 Création 3D (Gaia CAD)"); self.title.setObjectName("title")
        lay.addWidget(self.title)
        self.prompt = QLineEdit()
        self.prompt.setPlaceholderText("demande une pièce : ex 'support telephone inclinable 60mm, trou vis M3'")
        self.prompt.returnPressed.connect(self.generate)
        lay.addWidget(self.prompt)
        row = QHBoxLayout()
        self.btn = QPushButton("✨ Générer STL"); self.btn.setObjectName("primary")
        self.btn.clicked.connect(self.generate)
        row.addWidget(self.btn)
        self.btn_list = QPushButton("📂 Mes modèles")
        self.btn_list.clicked.connect(self.refresh_list)
        row.addWidget(self.btn_list)
        lay.addLayout(row)
        self.out = QPlainTextEdit(); self.out.setReadOnly(True)
        lay.addWidget(self.out)
        self.listw = QListWidget()
        lay.addWidget(self.listw)
        lay.addStretch()
        self.refresh_list()

    def generate(self):
        p = self.prompt.text().strip()
        if not p:
            self.out.setPlainText("écris une demande d'abord")
            return
        self.out.setPlainText("⏳ Gaia conçoit la pièce (sandbox CAD)…")
        d = api_post("/api/3d/generate", {"prompt": p})
        if "error" in d:
            self.out.setPlainText("❌ " + str(d["error"])[:200])
            return
        info = "✅ STL généré : %s\n  volume=%s  verts=%s  taille=%s Ko\n  %s" % (
            d.get("name"), d.get("volume"), d.get("verts"), d.get("size_kb"), d.get("stl"))
        self.out.setPlainText(info)
        self.refresh_list()

    def refresh_list(self):
        self.listw.clear()
        d = api_get("/api/3d/list")
        for m in (d.get("models") or []):
            self.listw.addItem("%s (%s Ko)" % (m.get("name"), m.get("size_kb")))


# ---------------------------------------------------------------------------
# 6) FENÊTRE PRINCIPALE + TRAY
# ---------------------------------------------------------------------------
class GaiaApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gaia-Supervisor")
        self.resize(900, 620)
        if ICON.exists():
            self.setWindowIcon(QIcon(str(ICON)))
        # serveur
        self.server = GaiaServerThread()
        self.server.started.connect(self._on_server)
        self.server.start()
        # detection du role (séparation prime / puissance) — IP lue depuis config (NORME: rien en dur)
        import gaia_common as _gc
        try:
            self.role = _gc.cfg("role") or (
                "prime" if (_gc.cfg("head_ip", "10.0.0.2") in (_gc.cfg("ollama_tete", "") or ""))
                else "puissance")
        except Exception:
            self.role = "puissance"
        # home principal: le Cube est l'interface (proto_12)
        from ui_cube import CubeHome
        self.home = CubeHome()
        self.setCentralWidget(self.home)
        self.setWindowTitle("Ga-ia-%s — Gaia-Supervisor" % self.role.capitalize())
        # --- Toolbar : bascule Offline/Online + voyant + dropdown modeles (Phase G) ---
        from core.ui_model_switcher import ModelSwitcher
        tb = self.addToolBar("ModelSwitcher")
        self.model_switcher = ModelSwitcher(self, api_base="http://127.0.0.1:8001")
        self.model_switcher.model_changed.connect(self._on_model_change)
        tb.addWidget(self.model_switcher)
        # barre de statut live
        self.statusBar().showMessage("⏳ Gaia démarre…")
        self._st = QTimer(self)
        self._st.timeout.connect(self._update_status)
        self._st.start(3000)
        # tray
        self.tray = QSystemTrayIcon(self)
        if ICON.exists():
            self.tray.setIcon(QIcon(str(ICON)))
        self.tray.setToolTip("Gaia-Supervisor")
        menu = QMenu()
        show_a = QAction("Afficher", self); show_a.triggered.connect(self.showNormal)
        quit_a = QAction("Quitter", self); quit_a.triggered.connect(self.close)
        menu.addAction(show_a); menu.addAction(quit_a)
        self.tray.setContextMenu(menu); self.tray.show()

    def _update_status(self):
        """Barre de statut live : modele, Ollama, mini-PC (mesh)."""
        try:
            d = api_get("/api/status")
            if "error" in d:
                self.statusBar().showMessage("⚠ serveur: " + str(d["error"])[:60])
                return
            model = d.get("model") or gc.cfg("chat_model")
            ollama = d.get("ollama_base") or "127.0.0.1:11434"
            mesh = d.get("mesh", {})
            mini = "🟢" if mesh.get("mini_pc") else "⚪"
            txt = f"🧠 {model}  |  🔗 Ollama {ollama}  |  🖥 mini-PC {mini}"
            self.statusBar().showMessage(txt)
        except Exception as e:
            self.statusBar().showMessage("⚠ statut: " + str(e)[:60])

    def _on_server(self, ok, msg):
        if ok:
            QTimer.singleShot(600, lambda: self.tab_sup.on_server(True))
        else:
            self.tab_sup.on_server(False)
            QMessageBox.warning(self, "Gaia", "Serveur: " + msg)

    def closeEvent(self, ev):
            try:
                self.server.stop()
            except Exception:
                pass
            # arrete proprement les timers enfants (CubeHome etc.)
            for w in self.findChildren(QWidget):
                stop = getattr(w, "stop", None)
                if callable(stop):
                    try:
                        stop()
                    except Exception:
                        pass
            ev.accept()

    def _on_model_change(self, model_id: str):
        """L'utilisateur a choisi un modele dans le dropdown -> on le persiste
        dans la config (NORME: source unique gaia_common). Le backend lit
        cfg('chat_model') au prochain appel."""
        try:
            import gaia_common as _gc
            _gc.set_cfg("chat_model", model_id)
            self.statusBar().showMessage(f"🧠 Modèle: {model_id}")
        except Exception as e:
            self.statusBar().showMessage(f"⚠ modèle non sauvegardé: {e}")


def main():
    app = QApplication(sys.argv)
    apply_theme(app)
    if ICON.exists():
        app.setWindowIcon(QIcon(str(ICON)))
    win = GaiaApp()
    win.show()
    rc = app.exec()
    sys.exit(rc)


if __name__ == "__main__":
    main()
