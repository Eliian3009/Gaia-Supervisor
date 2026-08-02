"""ui/widgets/viewer3d.py — STLViewer : visualisation 3D 2.5D (QPainter).

Rendu wireframe rotatif du maillage STL + texture cuir (procédurale).
Zero dependance (pas d'OpenGL/pyvista). 100% offline.
Double-clic dans le viewer -> QFileDialog pour ouvrir un STL (l'astuce
« double-clic pour ouvrir » est maintenant réelle). Les couleurs du rendu
(wireframe, textes, texture) sont relues du thème à chaque paintEvent.
"""
import math
from pathlib import Path

from PyQt6.QtWidgets import QWidget, QSizePolicy, QFileDialog
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QImage

from ui.themes import get_t


class STLViewer(QWidget):
    """Viewer 3D 2.5D : maillage STL wireframe + texture cuir, rotation auto."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(260, 260)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setToolTip("Double-clic : ouvrir un fichier STL")
        self._stl = None
        self._verts = []
        self._faces = []
        self._busy = False
        self._angle = 0.0
        self._leather = None
        self._make_leather()
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._spin)
        self._timer.start(40)

    def _make_leather(self):
        """Genere une texture cuir procedurale teintée du thème courant.

        Utilise setPixel (pas de QPainter) -> fonctionne meme sans QApplication.
        """
        t = get_t()
        # teinte de base issue du thème (panel/panel2) -> harmonie garantie
        base_r = int(t['panel2'][1:3], 16)
        base_g = int(t['panel2'][3:5], 16)
        base_b = int(t['panel2'][5:7], 16)
        img = QImage(128, 128, QImage.Format.Format_RGB32)
        import random
        random.seed(7)
        for y in range(128):
            for x in range(128):
                n = random.randint(-18, 18)
                v = (x * 7 + y * 13) % 40 + n
                r = max(8, min(255, base_r + v))
                g = max(8, min(255, base_g + v))
                b = max(8, min(255, base_b + v))
                img.setPixel(x, y, (r << 16) | (g << 8) | b)
        # craquelures (lignes sombres tracees en setPixel)
        dark = max(4, base_r - 60)
        for _ in range(40):
            x1 = random.randint(0, 127); y1 = random.randint(0, 127)
            dx = random.randint(-20, 20); dy = random.randint(-20, 20)
            steps = max(abs(dx), abs(dy), 1)
            for k in range(steps + 1):
                xx = x1 + dx * k // steps
                yy = y1 + dy * k // steps
                if 0 <= xx < 128 and 0 <= yy < 128:
                    img.setPixel(xx, yy, (dark << 16) | (dark << 8) | dark)
        self._leather = img

    def refresh_theme(self):
        """Régénère la texture avec les couleurs du nouveau thème."""
        self._make_leather()
        self.update()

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

    def mouseDoubleClickEvent(self, ev):
        """Ouvre un fichier STL via QFileDialog (affordance rendue réelle)."""
        path, _ = QFileDialog.getOpenFileName(
            self, "Ouvrir un modèle STL", "",
            "Fichiers STL (*.stl);;Tous les fichiers (*)")
        if path:
            self.set_stl(path)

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
        t = get_t()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect()
        # fond = texture cuir (thème)
        if self._leather:
            p.drawImage(rect, self._leather)
        else:
            p.fillRect(rect, QColor(t['panel']))
        # vignette
        from PyQt6.QtGui import QRadialGradient
        # signature (cx, cy, radius) : pas de QPointF (indisponible dans l'EXE bundle)
        grad = QRadialGradient(rect.center().x(), rect.center().y(), rect.width() * 0.7)
        grad.setColorAt(0, QColor(0, 0, 0, 0))
        grad.setColorAt(1, QColor(t['vignette']))
        p.setBrush(QBrush(grad)); p.setPen(Qt.PenStyle.NoPen)
        p.drawRect(rect)

        cx, cy = rect.width() / 2, rect.height() / 2
        accent = QColor(t['accent'])
        if self._busy:
            p.setPen(accent)
            p.setFont(QFont("Consolas", 11))
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter, "⏳ Génération...")
            p.end()
            super().paintEvent(ev)
            return
        if not self._verts:
            p.setPen(QColor(t['muted']))
            p.setFont(QFont("Consolas", 10))
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter,
                       "👁 Aucun modèle\n(double-clic pour ouvrir un STL)")
            p.end()
            super().paintEvent(ev)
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
        p.setPen(QPen(accent, 1.2, Qt.PenStyle.SolidLine))
        for f in self._faces[:400]:
            pts = [proj[i] for i in f if i < len(proj)]
            for i in range(len(pts)):
                a, b = pts[i], pts[(i+1) % len(pts)]
                p.drawLine(int(a[0]), int(a[1]), int(b[0]), int(b[1]))
        # nom du fichier
        p.setPen(QColor(t['muted']))
        p.setFont(QFont("Consolas", 9))
        nm = Path(self._stl).stem if self._stl else ""
        p.drawText(6, rect.height() - 8, "🧊 " + nm)
        p.end()  # termine le painter AVANT super().paintEvent (evite endPaint warning)
        super().paintEvent(ev)
