"""boot_splash.py — Écran de boot visuel Gaia-Opal (Volume V1 « Boot »).

Splash frameless, thème brun/grain Gaia (cohérent gaia-ui-theme), affiché
immédiatement au lancement (avant le boot du kernel dans os.py) pour ne plus
avoir « une fenêtre qui disparaît sans rien dire » pendant le chargement.

Conception (Trust=0, offline, jamais bloquant) :
  * Si PyQt6 est absent -> `start_boot_splash()` est un NO-OP gracieux
    (boot texte, pas de crash). Aucun process enfant ne démarre.
  * Le splash tourne dans un PROCESS ENFANT Qt AUTONOME (son propre main thread,
    sa propre QApplication) -> jamais de conflit avec la QApplication de
    gaia_opal.py (qui est un AUTRE process enfant de os.py). Une QApplication par
    process, dans son main thread : c'est le seul arrangement valide avec Qt.
  * `start_boot_splash(control_parent=...)` démarre le process enfant et retourne
    un handle thread-safe :
        splash = start_boot_splash()
        splash.set_stage("Mount ressources")   # -> écrit dans le tube de contrôle
        splash.mark_ready()                      # -> le process enfant se ferme
  * Le process enfant surveille un fichier de contrôle : dès qu'il existe, le
    splash fait son fade-out et se ferme (fallback auto_close).
  * Aucun asset externe : logo SVG inline + grain SVG data-URI.

Lancement du process enfant :
    python modules/boot_splash.py --control <fichier> [--title Gaia-Opal]
"""

from __future__ import annotations

import os
import sys
import time
from typing import Optional

try:
    from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, pyqtProperty, QByteArray
    from PyQt6.QtGui import QPainter, QColor, QBrush, QPen, QFont, QPolygonF, QPainterPath, QPixmap
    from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QProgressBar, QApplication
    from PyQt6.QtSvg import QSvgRenderer
    _HAS_QT = True
except Exception:  # noqa: BLE001 - splash jamais bloquant
    _HAS_QT = False


# --- Palette Gaia (cf. skill gaia-ui-theme) ---
_BG = "#120e0c"
_PANEL = "#1b1410"
_PANEL2 = "#241a14"
_INK = "#e8d9c5"
_MUTED = "#a08a72"
_ACCENT = "#cf9a6a"
_ALERT = "#d65a31"

_GRAIN_SVG = (
    "data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' width='120' height='120'>"
    "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2'/>"
    "</filter><rect width='100%25' height='100%25' filter='url(%23n)' opacity='0.5'/></svg>"
)

_LOGO_SVG = """<svg xmlns='http://www.w3.org/2000/svg' width='96' height='96' viewBox='0 0 96 96'>
  <defs><radialGradient id='g' cx='50%' cy='40%' r='60%'>
    <stop offset='0%' stop-color='#cf9a6a'/><stop offset='100%' stop-color='#7a4e28'/></radialGradient></defs>
  <circle cx='48' cy='48' r='30' fill='url(#g)'/>
  <circle cx='48' cy='48' r='38' fill='none' stroke='#cf9a6a' stroke-width='2' opacity='0.6'/>
  <path d='M48 18 L48 78 M18 48 L78 48' stroke='#120e0c' stroke-width='3' opacity='0.5'/>
  <circle cx='48' cy='48' r='8' fill='#120e0c'/>
</svg>"""


if _HAS_QT:

    class _GrainOverlay(QLabel):
        def __init__(self, parent=None):
            super().__init__(parent)
            self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            self.setStyleSheet(f"background-image:url('{_GRAIN_SVG}'); background-repeat:repeat;")

    class _LogoLabel(QLabel):
        """Rend le logo Gaia (SVG inline) via QSvgRenderer -> QPixmap (pas du texte)."""

        def __init__(self, svg: str, size: int = 96, parent=None):
            super().__init__(parent)
            self._svg = svg
            self._size = size
            self._px = None
            self._render()

        def _render(self):
            try:
                rend = QSvgRenderer()
                rend.load(QByteArray(self._svg.encode("utf-8")))
                px = QPixmap(self._size, self._size)
                px.fill(Qt.GlobalColor.transparent)
                p = QPainter(px)
                rend.render(p)
                p.end()
                self._px = px
                self.setFixedSize(self._size, self._size)
            except Exception:
                # fallback : affiche un symbole plutot que le code source
                self.setText("◆")
                self.setStyleSheet(f"color:{_ACCENT}; font-size:48px;")

        def paintEvent(self, ev):
            if self._px is not None:
                p = QPainter(self)
                p.drawPixmap(0, 0, self._px)
                p.end()
            else:
                super().paintEvent(ev)

    class BootSplash(QWidget):
        def __init__(self, title: str = "Gaia-Opal", auto_close_ms: int = 9000,
                     control_path: Optional[str] = None):
            super().__init__()
            self._title = title
            self._auto_close_ms = auto_close_ms
            self._control_path = control_path
            self._ready = False
            self._opacity = 1.0
            self._setup_ui()
            self._install_auto_close()
            self._pulse = 0.0
            self._timer = QTimer(self)
            self._timer.timeout.connect(self._tick)
            self._timer.start(40)
            if self._control_path:
                self._ctrl_timer = QTimer(self)
                self._ctrl_timer.timeout.connect(self._check_control)
                self._ctrl_timer.start(150)

        def _get_opacity(self) -> float:
            return self._opacity

        def _set_opacity(self, v: float):
            self._opacity = v
            self.setWindowOpacity(max(0.0, min(1.0, v)))

        opacity = pyqtProperty(float, _get_opacity, _set_opacity)

        def _setup_ui(self):
            self.setWindowFlags(
                Qt.WindowType.FramelessWindowHint
                | Qt.WindowType.WindowStaysOnTopHint
                | Qt.WindowType.SplashScreen
            )
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
            self.setFixedSize(420, 260)
            self._center_on_screen()

            root = QLabel(self)
            root.setGeometry(0, 0, 420, 260)
            root.setStyleSheet(
                f"background:{_PANEL}; border:1px solid {_PANEL2}; border-radius:14px;"
            )

            lay = QVBoxLayout(self)
            lay.setContentsMargins(28, 22, 28, 20)
            lay.setSpacing(10)

            logo = _LogoLabel(_LOGO_SVG, size=96)
            logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lay.addWidget(logo)

            self._title_lbl = QLabel(self._title)
            self._title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._title_lbl.setStyleSheet(
                f"color:{_INK}; font-size:22px; font-weight:600; letter-spacing:1px;"
            )
            lay.addWidget(self._title_lbl)

            sub = QLabel("Système d'exploitation local — Boot")
            sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
            sub.setStyleSheet(f"color:{_MUTED}; font-size:11px;")
            lay.addWidget(sub)

            lay.addStretch(1)

            self._stage_lbl = QLabel("Initialisation…")
            self._stage_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._stage_lbl.setStyleSheet(f"color:{_ACCENT}; font-size:12px;")
            lay.addWidget(self._stage_lbl)

            self._bar = QProgressBar()
            self._bar.setRange(0, 0)
            self._bar.setTextVisible(False)
            self._bar.setFixedHeight(6)
            self._bar.setStyleSheet(
                f"QProgressBar{{background:{_PANEL2}; border-radius:3px;}}"
                f"QProgressBar::chunk{{background:{_ACCENT}; border-radius:3px;}}"
            )
            lay.addWidget(self._bar)

            grain = _GrainOverlay(self)
            grain.setGeometry(0, 0, 420, 260)

        def _center_on_screen(self):
            try:
                sg = QApplication.primaryScreen().availableGeometry()
                self.move(
                    sg.x() + (sg.width() - self.width()) // 2,
                    sg.y() + (sg.height() - self.height()) // 2,
                )
            except Exception:
                pass

        def _install_auto_close(self):
            if self._auto_close_ms and self._auto_close_ms > 0:
                QTimer.singleShot(self._auto_close_ms, self.mark_ready)

        def _check_control(self):
            try:
                if self._control_path and os.path.exists(self._control_path):
                    self.mark_ready()
            except Exception:
                pass

        def _tick(self):
            if self._ready:
                self._opacity -= 0.08
                self.setWindowOpacity(self._opacity)
                if self._opacity <= 0.02:
                    self._timer.stop()
                    self.close()
                    # quitte la boucle d'event du process enfant (sinon app.exec() bloque)
                    try:
                        QApplication.instance().quit()
                    except Exception:
                        pass
                return
            self._pulse += 0.15

        def set_stage(self, msg: str):
            if hasattr(self, "_stage_lbl"):
                self._stage_lbl.setText(str(msg))

        def mark_ready(self):
            if self._ready:
                return
            self._ready = True
            self._stage_lbl.setText("Prêt.")
            try:
                self._timer.start(40)
            except Exception:
                pass

        def showEvent(self, ev):
            super().showEvent(ev)
            try:
                self.setWindowOpacity(1.0)
            except Exception:
                pass

else:
    class BootSplash:  # type: ignore
        def __init__(self, *a, **k):
            pass

        def show(self):
            pass

        def set_stage(self, msg: str):
            pass

        def mark_ready(self):
            pass

        def close(self):
            pass


class SplashHandle:
    """Handle thread-safe pour piloter le splash depuis le process lanceur.

    Le splash vit dans un process enfant (sa propre QApplication, son propre main
    thread). Les commandes (set_stage / mark_ready) agissent sur un fichier de
    contrôle + un tube, jamais sur l'objet Qt directement (process séparé).
    """

    def __init__(self, proc, control_path: str, pipe_w):
        self._proc = proc
        self._control_path = control_path
        self._pipe_w = pipe_w
        self._ready_flag = False

    def set_stage(self, msg: str):
        try:
            if self._pipe_w and not self._pipe_w.closed:
                self._pipe_w.write(msg + "\n")
                self._pipe_w.flush()
        except Exception:
            pass

    def mark_ready(self):
        if self._ready_flag:
            return
        self._ready_flag = True
        try:
            from pathlib import Path
            Path(self._control_path).touch()
        except Exception:
            pass
        try:
            if self._pipe_w and not self._pipe_w.closed:
                self._pipe_w.write("__READY__\n")
                self._pipe_w.flush()
        except Exception:
            pass


def start_boot_splash(title: str = "Gaia-Opal", auto_close_ms: int = 9000,
                      control_parent: Optional[str] = None) -> SplashHandle:
    """Démarre le splash dans un process enfant Qt autonome.

    Retourne un SplashHandle (no-op gracieux si PyQt6 absent). Le lanceur pilote
    via set_stage()/mark_ready().
    """
    if not _HAS_QT:
        class _NoopHandle:  # type: ignore
            def set_stage(self, *a, **k):
                pass

            def mark_ready(self, *a, **k):
                pass

        return _NoopHandle()

    import subprocess
    from pathlib import Path

    parent = Path(control_parent) if control_parent else Path(os.environ.get("GAIA_BASE", "."))
    parent.mkdir(parents=True, exist_ok=True)
    control_path = str(parent / ".gaia_splash_done")
    try:
        Path(control_path).unlink(missing_ok=True)
    except Exception:
        pass

    r, w = os.pipe()
    script = str(Path(__file__).resolve())
    proc = subprocess.Popen(
        [sys.executable, script, "--control", control_path],
        stdin=r, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        close_fds=False,
    )
    os.close(r)
    pipe_w = os.fdopen(w, "w", encoding="utf-8", errors="replace")
    return SplashHandle(proc, control_path, pipe_w)


def _grab_save(widget, path: str):
    try:
        widget.grab().save(path)
    except Exception:
        pass


def _run_as_child():
    """Point d'entrée du process enfant : lit --control + tube, affiche le splash."""

    def _do_grab(path: str):
        # capture apres le paint event (1.2s) ; le parent tuera le process
        QTimer.singleShot(1200, lambda: _grab_save(splash, path))

    control_path = None
    grab_path = None
    for i, a in enumerate(sys.argv):
        if a == "--control" and i + 1 < len(sys.argv):
            control_path = sys.argv[i + 1]
        if a == "--grab" and i + 1 < len(sys.argv):
            grab_path = sys.argv[i + 1]
    app = QApplication(sys.argv)
    splash = BootSplash(control_path=control_path)
    splash.show()
    if grab_path:
        _do_grab(grab_path)

    import threading

    def _reader():
        try:
            for line in sys.stdin:
                line = line.strip()
                if not line:
                    continue
                if line == "__READY__":
                    # poste vers le thread UI (Qt non thread-safe depuis un thread)
                    QTimer.singleShot(0, splash.mark_ready)
                else:
                    QTimer.singleShot(0, lambda m=line: splash.set_stage(m))
        except Exception:
            pass

    threading.Thread(target=_reader, daemon=True).start()
    app.exec()
    try:
        if control_path:
            Path(control_path).unlink(missing_ok=True)
    except Exception:
        pass


def _demo():
    """Test visuel hors lanceur (double-clic sur le .py) : splash autonome."""
    if not _HAS_QT:
        print("[boot_splash] PyQt6 absent — aucun splash (mode texte).")
        return
    h = start_boot_splash()
    steps = ["Résolution GAIA_BASE", "Mount ressources", "Démarrage services", "Prêt."]
    for i, step in enumerate(steps):
        time.sleep(0.8)
        h.set_stage(step)
    time.sleep(0.6)
    h.mark_ready()
    time.sleep(1.0)


if __name__ == "__main__":
    if "--control" in sys.argv:
        _run_as_child()
    else:
        _demo()
