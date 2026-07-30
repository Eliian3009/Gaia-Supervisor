"""ui_cube.py - Simulation UI cinematique "Ga-ia Cube" (style proto_12: 02+03+07).
Cube de verre crystalin flottant dans encre noir metallique, 6 faces eclatees,
texte lumineux. SIMULATION 2.5D (QPainter, pas OpenGL) -> fidele au proto_12,
zero dependance supplementaire. Interactions: survol (physique leger),
double-clic (coule dans l'encre), 1-clic (renommage "Nom du projet").
Les 6 faces sont mappees sur les donnees reelles Gaia.
NORME: import gaia_common, api_get/api_post depuis le meme module que gaia_app.
"""
import math, random
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton,
                             QHBoxLayout, QMessageBox)
from PyQt6.QtCore import Qt, QTimer, QPointF, QSizeF, QRectF
from PyQt6.QtGui import (QPainter, QColor, QPen, QBrush, QRadialGradient,
                         QLinearGradient, QFont, QPainterPath, QTransform)

INK = QColor(10, 14, 18)
INK2 = QColor(26, 42, 51)
CRY = QColor(168, 255, 208)   # vert crystalin doux (#A8FFD0)
CRY_DK = QColor(80, 160, 130)
XBOX = QColor(108, 255, 61)

# mapping faces -> donnees reelles
FACES = [
    ("1. Preparation",      "/api/agenda"),
    ("2. Arborescence",     "/api/network/intrusion"),
    ("3. Code & 3D",        "/api/3d/list"),
    ("4. Documents",        "/api/memory/list"),
    ("5. Tests & Verif",    "/api/health"),
    ("6. Statut & Notifs",  "/api/offload/status"),
]


def _api_get(path):
    """Delegue a api_get de gaia_app (NORME: unique client HTTP local)."""
    from gaia_app import api_get
    return api_get(path)


class CubeScene(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(520, 420)
        self.renaming = False
        self.project_name = "Projet sans nom"
        self._face_data = {}  # cache des données API par face
        self._data_loaded = False

    def stop(self):
        pass  # plus de timer à arrêter

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            # 1-clic: renommage
            self.renaming = True
            self.update()

    def mouseDoubleClickEvent(self, e):
        # double-clic: valider renommage
        self.renaming = False
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        # --- fond encre metallique ---
        g = QLinearGradient(0, 0, w, h)
        g.setColorAt(0, INK); g.setColorAt(1, QColor(6, 9, 12))
        p.fillRect(0, 0, w, h, g)
        # --- cube statique (centré) ---
        cx, cy = w/2, h/2
        self._draw_cube(p, cx, cy)
        # --- texte lumineux centre ---
        p.setPen(QPen(XBOX))
        p.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        p.drawText(QRectF(cx-120, cy-40, 240, 60),
                    Qt.AlignmentFlag.AlignCenter,
                    "Quelle sera votre\ncréation cette fois-ci")
        # --- 6 faces eclatees (statiques, data en cache) ---
        self._draw_faces(p, cx, cy)
        # --- overlay renommage ---
        if self.renaming:
            p.fillRect(0, 0, w, h, QColor(0, 0, 0, 140))
            p.setPen(QPen(CRY)); p.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
            p.drawText(QRectF(0, h/2-60, w, 30), Qt.AlignmentFlag.AlignCenter, "Nom du projet")
            p.setPen(QPen(XBOX)); p.setFont(QFont("Segoe UI", 10))
            p.drawText(QRectF(0, h/2-20, w, 24), Qt.AlignmentFlag.AlignCenter,
                       "(double-clic ailleurs pour valider)")
            p.setPen(QPen(XBOX)); p.setFont(QFont("Segoe UI", 12))
            p.drawText(QRectF(0, cy, self.width(), 24), Qt.AlignmentFlag.AlignCenter,
                       "> " + self.project_name)

    def _draw_cube(self, p, cx, cy):
        s = 70
        alpha = 120
        pts = [
            QPointF(cx-s, cy-s*0.5), QPointF(cx+s, cy-s*0.5),
            QPointF(cx+s, cy+s*0.5), QPointF(cx-s, cy+s*0.5),
            QPointF(cx-s*0.6, cy-s), QPointF(cx+s*0.6, cy-s),
            QPointF(cx+s*0.6, cy+s), QPointF(cx-s*0.6, cy+s),
        ]
        path = QPainterPath()
        path.moveTo(pts[0]); path.lineTo(pts[1]); path.lineTo(pts[2]); path.lineTo(pts[3]); path.closeSubpath()
        col = QColor(CRY.red(), CRY.green(), CRY.blue(), alpha)
        p.fillPath(path, col)
        p.setPen(QPen(CRY, 1.5, Qt.PenStyle.SolidLine))
        p.drawPath(path)
        p.setPen(QPen(CRY_DK, 1))
        for a, b in [(0,4),(1,5),(2,6),(3,7)]:
            p.drawLine(pts[a], pts[b])
        p.drawLine(pts[4], pts[5]); p.drawLine(pts[6], pts[7])

    def _draw_faces(self, p, cx, cy):
        # Données statiques affichées (pas d'appel HTTP dans paintEvent)
        for i, (label, path) in enumerate(FACES):
            ang = i * math.pi / 3  # angle fixe, pas d'animation
            r = 150
            fx = cx + math.cos(ang) * r
            fy = cy + math.sin(ang) * r * 0.7
            p.setPen(QPen(CRY, 1))
            p.setBrush(QColor(12, 22, 17, 200))
            p.drawRoundedRect(QRectF(fx-55, fy-22, 110, 44), 6, 6)
            p.setPen(QPen(CRY))
            p.setFont(QFont("Segoe UI", 8))
            # Affiche le label + data en cache si dispo
            cached = self._face_data.get(path, "")
            display = label
            if cached:
                display = f"{label}\n{cached}"
            p.drawText(QRectF(fx-52, fy-20, 104, 40),
                        Qt.AlignmentFlag.AlignCenter, display)

    def load_face_data(self):
        """Appelé depuis l'extérieur (timer lent) pour charger les données API en cache."""
        from gaia_app import api_get
        for label, path in FACES:
            try:
                d = api_get(path)
                if "error" not in d:
                    # Extrait une info courte selon l'endpoint
                    if "agenda" in path:
                        items = d.get("agenda") or []
                        self._face_data[path] = f"{len(items)} entrées"
                    elif "network" in path:
                        total = d.get("total_connected") or d.get("connected") or 0
                        self._face_data[path] = f"{len(total) if isinstance(total, list) else total} appareils"
                    elif "3d" in path:
                        models = d.get("models") or []
                        self._face_data[path] = f"{len(models)} modèles"
                    elif "memory" in path:
                        self._face_data[path] = f"{len(d)} notes" if isinstance(d, list) else "OK"
                    elif "health" in path:
                        self._face_data[path] = f"Score {d.get('score', '?')}/100"
                    elif "offload" in path:
                        self._face_data[path] = "OK" if d.get("ok") else "OFF"
                else:
                    self._face_data[path] = "err"
            except Exception:
                self._face_data[path] = "err"
        self._data_loaded = True
        self.update()  # rafraîchit l'affichage avec les nouvelles données


class PanelCube(QWidget):
    """Onglet 🧊 Cube — simulation UI cinematique (proto_12)."""
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        self.scene = CubeScene()
        lay.addWidget(self.scene)
        bar = QHBoxLayout()
        self.name_edit = QLineEdit(self.scene.project_name)
        self.name_edit.setPlaceholderText("Nom du projet")
        bar.addWidget(QLabel("🧊 Nom:"))
        bar.addWidget(self.name_edit)
        btn = QPushButton("Valider")
        btn.clicked.connect(self._validate)
        bar.addWidget(btn)
        lay.addLayout(bar)
        hint = QLabel("1-clic = renomme · Double-clic = valide · Données rafraîchies auto (15s)")
        hint.setObjectName("sub"); hint.setWordWrap(True)
        lay.addWidget(hint)

        # Timer lent pour charger les données API (hors paintEvent)
        self._data_timer = QTimer(self)
        self._data_timer.timeout.connect(self._load_face_data)
        self._data_timer.start(15000)  # 15 secondes
        # Premier chargement immédiat
        QTimer.singleShot(500, self._load_face_data)

    def _load_face_data(self):
        if self.isVisible():
            self.scene.load_face_data()

    def _validate(self):
        self.scene.project_name = self.name_edit.text() or "Projet sans nom"
        self.scene.renaming = False
        self.scene.update()

    def stop(self):
        try:
            self._data_timer.stop()
        except Exception:
            pass


class PanelGithub(QWidget):
    """Recherche GitHub + injection de lien/repo a analyser/cloner.
    Moteur: modules.github_search (API publique, clone local optionnel)."""
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        self.title = QLabel("🔎 Recherche GitHub")
        self.title.setObjectName("title")
        lay.addWidget(self.title)
        row = QHBoxLayout()
        self.q = QLineEdit(); self.q.setPlaceholderText("rechercher un repo (ex: local llm rag)")
        self.q.returnPressed.connect(self._search)
        row.addWidget(self.q)
        b = QPushButton("🔍"); b.clicked.connect(self._search); row.addWidget(b)
        lay.addLayout(row)
        row2 = QHBoxLayout()
        self.link = QLineEdit(); self.link.setPlaceholderText("coller un lien GitHub a analyser/cloner")
        row2.addWidget(self.link)
        b2 = QPushButton("⬇ Cloner/Analyser"); b2.clicked.connect(self._inject); row2.addWidget(b2)
        lay.addLayout(row2)
        self.out = QPlainTextEdit(); self.out.setReadOnly(True)
        lay.addWidget(self.out)
        lay.addStretch()

    def _search(self):
        from modules.github_search import search_repos
        self.out.setPlainText("⏳ recherche…")
        res = search_repos(self.q.text().strip())
        if isinstance(res, dict) and "error" in res:
            self.out.setPlainText("❌ " + res["error"]); return
        lines = [f"🔎 {len(res)} repos :", ""]
        for r in res:
            lines.append(f"★ {r['stars']}  {r['name']}\n   {r['desc'][:80]}\n   {r['url']}")
        self.out.setPlainText("\n".join(lines))

    def _inject(self):
        from modules.github_search import clone_or_pull, repo_info, analyze_local
        url = self.link.text().strip()
        if not url:
            return
        self.out.setPlainText("⏳ clone/analyse…")
        parts = url.rstrip("/").replace(".git","").split("/")
        owner, repo = (parts[-2], parts[-1]) if len(parts) >= 2 else (None, None)
        info = repo_info(owner, repo) if owner else {}
        cl = clone_or_pull(url)
        if "error" in cl:
            self.out.setPlainText("❌ clone: " + cl["error"]); return
        an = analyze_local(cl["path"])
        txt = f"✅ {cl['action']} -> {cl['path']}\n"
        if "error" not in info:
            txt += f"★ {info.get('stars')}  {info.get('lang')}\n{info.get('desc','')}\n"
        txt += f"\n📁 {an.get('files')} fichiers, deps: {', '.join(an.get('deps',[]))}\n"
        txt += "Exemple: " + ", ".join(an.get("sample", [])[:8])
        self.out.setPlainText(txt)

class CubeHome(QWidget):
    """Home principal: le Cube est l'interface. CubeScene plein ecran +
    dock lateral discret de raccourcis vers les panneaux (faces 6 + modules).
    Clique une face/raccourci -> ouvre le panneau dans une fenetre modale.
    Import local de gaia_app (evite circular import: gaia_app importe ui_cube)."""
    FACES_OPEN = [
        ("1. Preparation", "PanelAgenda"),
        ("2. Arborescence", "PanelReseau"),
        ("3. Code & 3D", "Panel3D"),
        ("4. Documents", "PanelMemoire"),
        ("5. Tests & Verif", "PanelSante"),
        ("6. Statut & Notifs", "PanelCourriel"),
    ]
    MODULES = [
        ("👁 Supervision", "PanelSupervision"),
        ("🏠 Domotique", "PanelDomotic"),
        ("💭 Rêves", "PanelReves"),
        ("🔎 GitHub", "PanelGithub"),
    ]

    def __init__(self):
        super().__init__()
        import gaia_app as _ga
        self._panels = {n: getattr(_ga, n) for n in
                        [p[1] for p in self.FACES_OPEN] + [p[1] for p in self.MODULES]}
        lay = QHBoxLayout(self)
        self.scene = CubeScene()
        lay.addWidget(self.scene, 3)
        dock = QVBoxLayout()
        title = QLabel("🧊 Ga-ia — Cube")
        title.setObjectName("title")
        dock.addWidget(title)
        for label, pname in self.FACES_OPEN:
            b = QPushButton(label)
            b.clicked.connect(lambda _=None, pname=pname: self._open(pname))
            dock.addWidget(b)
        dock.addWidget(QLabel("———"))
        for label, pname in self.MODULES:
            b = QPushButton(label)
            b.clicked.connect(lambda _=None, pname=pname: self._open(pname))
            dock.addWidget(b)
        dock.addStretch()
        lay.addLayout(dock, 1)

        # Timer lent pour charger les données API
        self._data_timer = QTimer(self)
        self._data_timer.timeout.connect(self._load_face_data)
        self._data_timer.start(15000)
        QTimer.singleShot(500, self._load_face_data)

    def _load_face_data(self):
        if self.isVisible():
            self.scene.load_face_data()

    def _open(self, pname):
        P = self._panels.get(pname)
        if not P:
            return
        try:
            w = P()
            w.setWindowFlags(Qt.WindowType.Window)
            w.show()
            w.raise_()
        except Exception as e:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "Gaia", "Ouverture: " + str(e)[:120])

    def stop(self):
        try:
            self._data_timer.stop()
        except Exception:
            pass


