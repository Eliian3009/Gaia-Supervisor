"""ui/widgets/viewer3d.py — STLViewer : visualisation 3D 2.5D (QPainter).

Rendu wireframe rotatif du maillage STL + texture VIEUX CUIR (procédurale,
brun rouille). Zero dependance (pas d'OpenGL/pyvista). 100% offline.
"""
import math
from pathlib import Path

from PyQt6.QtWidgets import QWidget, QSizePolicy
from PyQt6.QtCore import Qt, QTimer, QPoint
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QImage

class STLViewer(QWidget):
    """Viewer 3D 2.5D : maillage STL wireframe + texture cuir, rotation auto."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(260, 260)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._stl = None
        self._verts = []
        self._faces = []
        self._busy = False
        self._angle = 0.0
        self._leather = self._make_leather()
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._spin)
        self._timer.start(40)

    def _make_leather(self):
        """Genere une texture vieux cuir procedural (QImage grain + craquelures).

        Utilise setPixel (pas de QPainter) -> fonctionne meme sans QApplication
        (headless/instanciation precoce). Retourne toujours un QImage valide.
        """
        img = QImage(128, 128, QImage.Format.Format_RGB32)
        import random
        random.seed(7)
        for y in range(128):
            for x in range(128):
                n = random.randint(-18, 18)
                base = 70 + (x * 7 + y * 13) % 40 + n
                r = max(40, min(150, base + 35))
                g = max(25, min(110, base))
                b = max(10, min(70, base - 30))
                img.setPixel(x, y, (r << 16) | (g << 8) | b)
        # craquelures (lignes sombres tracees en setPixel)
        for _ in range(40):
            x1 = random.randint(0, 127); y1 = random.randint(0, 127)
            dx = random.randint(-20, 20); dy = random.randint(-20, 20)
            steps = max(abs(dx), abs(dy), 1)
            for k in range(steps + 1):
                xx = x1 + dx * k // steps
                yy = y1 + dy * k // steps
                if 0 <= xx < 128 and 0 <= yy < 128:
                    img.setPixel(xx, yy, (35 << 16) | (18 << 8) | 8)
        return img
    def set_stl(self, path):
        """Charge un STL et extrait verts/faces (trimesh si dispo, sinon vide)."""
        self._stl = str(path)
        self._verts, self._faces = [], []
        try:
            import trimesh
            m = trimesh.load(str(path))
            self._verts = m.vertices.tolist()
            self._faces = m.faces.tolist()
        except Exception:
            self._verts, self._faces = [], []
        self._busy = False
        self.update()

    def set_busy(self, busy):
        self._busy = busy
        self.update()

    def _spin(self):
        if not self._busy:
            self._angle = (self._angle + 0.04) % (math.pi * 2)
        self.update()

    def _project(self, v):
        """Projette un sommet 3D (rotation Y) en 2D isométrique."""
        x, y, z = v
        a = self._angle
        xr = x * math.cos(a) - z * math.sin(a)
        zr = x * math.sin(a) + z * math.cos(a)
        # isométrique simple
        sx = (xr - zr) * 0.7
        sy = (xr + zr) * 0.35 - y
        return sx, sy
    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect()
        # fond = texture vieux cuir
        if self._leather:
            p.drawImage(rect, self._leather)
        else:
            p.fillRect(rect, QColor(45, 28, 14))
        # vignette
        from PyQt6.QtGui import QRadialGradient
        # signature (cx, cy, radius) : pas de QPointF (indisponible dans l'EXE bundle)
        grad = QRadialGradient(rect.center().x(), rect.center().y(), rect.width() * 0.7)
        grad.setColorAt(0, QColor(0, 0, 0, 0))
        grad.setColorAt(1, QColor(15, 8, 3, 160))
        p.setBrush(QBrush(grad)); p.setPen(Qt.PenStyle.NoPen)
        p.drawRect(rect)

        cx, cy = rect.width() / 2, rect.height() / 2
        if self._busy:
            p.setPen(QColor(232, 137, 58))
            p.setFont(QFont("Consolas", 11))
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter, "⏳ Génération...")
            return
        if not self._verts:
            p.setPen(QColor(184, 145, 106))
            p.setFont(QFont("Consolas", 10))
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter,
                       "👁 Aucun modèle\n(double-clic pour ouvrir)")
            return
        xs = [v[0] for v in self._verts]; ys = [v[1] for v in self._verts]; zs = [v[2] for v in self._verts]
        if xs:
            cxm = (min(xs) + max(xs)) / 2; cym = (min(ys) + max(ys)) / 2; czm = (min(zs) + max(zs)) / 2
            sc = 110.0 / (max(max(xs)-min(xs), max(ys)-min(ys), max(zs)-min(zs), 1) + 1)
        else:
            cxm = cym = czm = 0; sc = 1
        proj = []
        for v in self._verts:
            sx, sy = self._project((v[0]-cxm, v[1]-cym, v[2]-czm))
            proj.append((cx + sx * sc, cy - sy * sc))
        # wireframe (arêtes des faces)
        p.setPen(QPen(QColor(232, 137, 58), 1.2, Qt.PenStyle.SolidLine))
        for f in self._faces[:400]:
            pts = [proj[i] for i in f if i < len(proj)]
            for i in range(len(pts)):
                a, b = pts[i], pts[(i+1) % len(pts)]
                p.drawLine(int(a[0]), int(a[1]), int(b[0]), int(b[1]))
        # nom du fichier
        p.setPen(QColor(232, 137, 58))
        p.setFont(QFont("Consolas", 9))
        nm = Path(self._stl).stem if self._stl else ""
        p.drawText(6, rect.height() - 8, "🧊 " + nm)
        p.end()  # termine le painter AVANT super().paintEvent (evite endPaint warning)
        super().paintEvent(ev)

