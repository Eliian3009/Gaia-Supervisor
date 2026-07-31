"""
ui_model_switcher.py - Composant UI Offline/Online (NORME : UI mince, logique dans le backend).

Bouton bascule Offline/Online + voyant (vert=online, rouge=offline) + dropdown
de modeles alimente par /api/models (source unique : core.models_config via l'API).

Utilisation dans gaia_app.py :
    from core.ui_model_switcher import ModelSwitcher
    self.model_switcher = ModelSwitcher(self)
    self.toolbar.addWidget(self.model_switcher)
"""
from PyQt6.QtWidgets import (QWidget, QPushButton, QComboBox, QHBoxLayout, QLabel,
                              QFrame)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor


class ModelSwitcher(QFrame):
    """Bouton Offline/Online + voyant + dropdown modeles."""

    model_changed = pyqtSignal(str)   # emis quand l'utilisateur choisit un modele
    online_toggled = pyqtSignal(bool) # emis quand on bascule offline/online

    def __init__(self, parent=None, api_base="http://127.0.0.1:8001"):
        super().__init__(parent)
        self.api_base = api_base
        self.online = False
        self._build()

    def _build(self):
        lay = QHBoxLayout(self)
        lay.setContentsMargins(6, 2, 6, 2)
        lay.setSpacing(6)

        # voyant d'etat
        self.dot = QLabel("●")
        self.dot.setFixedSize(14, 14)
        self._set_dot(False)
        lay.addWidget(self.dot)

        # bouton bascule
        self.btn = QPushButton("Offline")
        self.btn.setCheckable(True)
        self.btn.clicked.connect(self._toggle)
        lay.addWidget(self.btn)

        # dropdown modeles
        self.combo = QComboBox()
        self.combo.setMinimumWidth(240)
        self.combo.currentTextChanged.connect(self._on_combo)
        lay.addWidget(self.combo)

        self._load_models()

    def _set_dot(self, online: bool):
        color = "#22c55e" if online else "#ef4444"  # vert / rouge
        self.dot.setStyleSheet(f"color:{color}")

    def _toggle(self, checked: bool):
        self.online = checked
        self.btn.setText("Online" if checked else "Offline")
        self._set_dot(checked)
        self._load_models()
        self.online_toggled.emit(checked)

    def _on_combo(self, text: str):
        # recupere l'id du modele selectionne via le userData
        idx = self.combo.currentIndex()
        mid = self.combo.itemData(idx)
        if mid:
            self.model_changed.emit(mid)

    def _load_models(self):
        """Recupere la liste depuis /api/models (backend = source unique)."""
        self.combo.clear()
        try:
            import urllib.request, json
            url = f"{self.api_base}/api/models?online={'true' if self.online else 'false'}"
            with urllib.request.urlopen(url, timeout=5) as r:
                data = json.load(r)
            for m in data.get("models", []):
                self.combo.addItem(m["label"], m["id"])
        except Exception:
            # fallback offline minimal si l'API ne repond pas
            self.combo.addItem("Nemotron Nano 9B (local, privé)", "nemotron-nano:9b")
