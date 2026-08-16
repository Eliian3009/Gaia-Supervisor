"""
ui_model_switcher.py - Composant UI Offline/Online (NORME : UI mince, logique dans le backend).

Bouton bascule Offline/Online + voyant (vert=online, rouge=offline) + dropdown
de modèles alimenté par /api/models (source unique : core.models_config via l'API).

Utilisation dans gaia_app.py :
    from core.ui_model_switcher import ModelSwitcher
    self.model_switcher = ModelSwitcher(self)
    self.toolbar.addWidget(self.model_switcher)
"""
from __future__ import annotations

import json
from typing import Optional

from PyQt6.QtCore import Qt, pyqtSignal, QUrl, QObject, QThread, QMetaObject
from PyQt6.QtWidgets import (QWidget, QPushButton, QComboBox, QHBoxLayout, QLabel,
                              QFrame)
from PyQt6.QtGui import QColor
from PyQt6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply
try:
    import sip  # PyQt6 : vérifie si un widget est détruit avant d'accéder à ses slots (anti-crash V166)
except ImportError:  # pragma: no cover
    sip = None  # fallback si sip absent

# Configuration centralisée (source unique)
try:
    from gaia_common.cfg import get_config
except Exception:  # pragma: no cover - fallback si config indisponible
    def get_config() -> dict:
        return {"api": {"base_url": "http://127.0.0.1:8001"}}


class _ModelLoader(QObject):
    """Worker asynchrone pour charger les modèles sans bloquer l'UI."""
    finished = pyqtSignal(list)      # liste de (label, model_id)
    error = pyqtSignal(str)

    def __init__(self, api_base: str, online: bool, parent: Optional[QObject] = None):
        super().__init__(parent)
        self.api_base = api_base.rstrip("/")
        self.online = online
        self._nam = QNetworkAccessManager(self)
        self._reply: Optional[QNetworkReply] = None

    def load(self) -> None:
        url = QUrl(f"{self.api_base}/api/models")
        query = url.queryItems()
        query.append(("online", "true" if self.online else "false"))
        url.setQueryItems(query)

        req = QNetworkRequest(url)
        req.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, "application/json")
        self._reply = self._nam.get(req)
        self._reply.finished.connect(self._on_finished)

    def _on_finished(self) -> None:
        reply = self._reply
        if not reply:
            self.error.emit("Réponse réseau nulle")
            return

        if reply.error() != QNetworkReply.NetworkError.NoError:
            self.error.emit(f"Erreur réseau: {reply.errorString()}")
            reply.deleteLater()
            self._reply = None
            return

        # Vérifier le code HTTP
        status = reply.attribute(QNetworkRequest.Attribute.HttpStatusCodeAttribute)
        if status is not None and not (200 <= int(status) < 300):
            self.error.emit(f"HTTP {status}")
            reply.deleteLater()
            self._reply = None
            return

        try:
            data = json.loads(bytes(reply.readAll()).decode("utf-8"))
            models = data.get("models", [])
            result = [(m.get("label", m.get("id", "")), m.get("id", "")) for m in models if m.get("id")]
            self.finished.emit(result)
        except json.JSONDecodeError as e:
            self.error.emit(f"JSON invalide: {e}")
        except Exception as e:
            self.error.emit(f"Erreur parsing: {e}")
        finally:
            reply.deleteLater()
            self._reply = None

    def abort(self) -> None:
        if self._reply:
            self._reply.abort()
            self._reply.deleteLater()
            self._reply = None


class ModelSwitcher(QFrame):
    """Bouton Offline/Online + voyant + dropdown modèles (chargement asynchrone)."""

    model_changed = pyqtSignal(str)     # émis quand l'utilisateur choisit un modèle
    online_toggled = pyqtSignal(bool)   # émis quand on bascule offline/online
    models_loaded = pyqtSignal(list)    # émis quand la liste est rafraîchie (label, id)

    def _guard_slot(self, fn):
        """Décore un slot PyQt : anti-crash cross-thread (V166-style).

        Vérifie sip.isdeleted(self) avant exécution → si le widget est détruit
        pendant un slot déclenché par un thread, on ignore silencieusement
        au lieu de lever RuntimeError.
        """
        def wrapper(*args, **kwargs):
            if sip is not None and sip.isdeleted(self):
                return None  # widget détruit → no-op
            return fn(*args, **kwargs)
        return wrapper


    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        cfg = get_config()
        self._api_base = cfg.get("api", {}).get("base_url", "http://127.0.0.1:8001")
        self._online = False
        self._loader_thread: Optional[QThread] = None
        self._loader: Optional[_ModelLoader] = None
        self._pending_online: Optional[bool] = None  # pour éviter les courses
        self._build()

    def _build(self) -> None:
        lay = QHBoxLayout(self)
        lay.setContentsMargins(6, 2, 6, 2)
        lay.setSpacing(6)

        # voyant d'état
        self.dot = QLabel("●")
        self.dot.setFixedSize(14, 14)
        self._set_dot(False)
        lay.addWidget(self.dot)

        # bouton bascule
        self.btn = QPushButton("Offline")
        self.btn.setCheckable(True)
        self.btn.setToolTip("Basculer entre mode hors-ligne (local) et en ligne (API)")
        self.btn.clicked.connect(self._toggle)
        lay.addWidget(self.btn)

        # dropdown modèles
        self.combo = QComboBox()
        self.combo.setMinimumWidth(240)
        self.combo.currentTextChanged.connect(self._on_combo)
        lay.addWidget(self.combo)

        # Chargement initial (offline)
        self._load_models_async()

    def _set_dot(self, online: bool) -> None:
        color = "#22c55e" if online else "#ef4444"  # vert / rouge
        self.dot.setStyleSheet(f"color:{color}; font-size: 12px;")

    def _toggle(self, checked: bool) -> None:
        # Éviter les appels concurrents : on mémorise l'état souhaité
        self._pending_online = checked
        self._online = checked
        self.btn.setText("Online" if checked else "Offline")
        self._set_dot(checked)
        self.online_toggled.emit(checked)
        self._load_models_async()

    def _on_combo(self, _text: str) -> None:
        idx = self.combo.currentIndex()
        mid = self.combo.itemData(idx)
        if mid:
            self.model_changed.emit(mid)

    def _load_models_async(self) -> None:
        """Lance le chargement asynchrone des modèles."""
        # Nettoyer l'ancien loader si présent
        if self._loader_thread and self._loader_thread.isRunning():
            self._loader.abort()
            self._loader_thread.quit()
            self._loader_thread.wait(500)

        self.combo.clear()
        self.combo.addItem("Chargement…", "")

        self._loader_thread = QThread(self)
        self._loader = _ModelLoader(self._api_base, self._online)
        self._loader.moveToThread(self._loader_thread)

        self._loader_thread.started.connect(self._loader.load)
        self._loader.finished.connect(self._guard_slot(self._on_models_loaded))
        self._loader.error.connect(self._guard_slot(self._on_models_error))
        self._loader.finished.connect(self._loader_thread.quit)
        self._loader.error.connect(self._loader_thread.quit)
        self._loader_thread.finished.connect(self._loader_thread.deleteLater)
        self._loader_thread.finished.connect(self._loader.deleteLater)

        self._loader_thread.start()

    def _on_models_loaded(self, models: list[tuple[str, str]]) -> None:
        # Si l'état a changé pendant le chargement, relancer pour le bon état
        if self._pending_online is not None and self._pending_online != self._online:
            self._pending_online = None
            self._load_models_async()
            return

        self._pending_online = None
        self.combo.clear()

        if not models:
            try:
                from core.models_config import default_model, list_models

                local = list_models(online=False)
                if local:
                    m = local[0]
                    label, mid = m["label"], m["id"]
                else:
                    mid = default_model(online=False)
                    label = f"{mid} (local, privé)"
            except Exception:
                from core.gaia_common import CHAT_MODEL_DEFAULT, cfg
                mid = cfg("chat_model", CHAT_MODEL_DEFAULT)
                label = f"{mid} (local, privé)"
            self.combo.addItem(label, mid)
        else:
            for label, mid in models:
                self.combo.addItem(label, mid)

        self.models_loaded.emit(models)

    def _on_models_error(self, msg: str) -> None:
        # En cas d'erreur, on garde le fallback et on log
        self._pending_online = None
        self.combo.clear()
        try:
            from core.models_config import default_model, list_models

            local = list_models(online=False)
            if local:
                m = local[0]
                label, mid = m["label"], m["id"]
            else:
                mid = default_model(online=False)
                label = f"{mid} (local, privé)"
        except Exception:
            from core.gaia_common import CHAT_MODEL_DEFAULT, cfg
            mid = cfg("chat_model", CHAT_MODEL_DEFAULT)
            label = f"{mid} (local, privé)"
        self.combo.addItem(label, mid)
        # Optionnel : émettre un signal d'erreur pour affichage toast/log
        # self.models_load_failed.emit(msg)

    # --- API publique ---

    def set_online(self, online: bool) -> None:
        """Force l'état online/offline (ex: depuis le backend)."""
        if online != self._online:
            self.btn.setChecked(online)
            self._toggle(online)

    def set_current_model(self, model_id: str) -> bool:
        """Sélectionne un modèle par son ID. Retourne True si trouvé."""
        for i in range(self.combo.count()):
            if self.combo.itemData(i) == model_id:
                self.combo.setCurrentIndex(i)
                return True
        return False

    def get_current_model_id(self) -> Optional[str]:
        """Retourne l'ID du modèle actuellement sélectionné."""
        idx = self.combo.currentIndex()
        return self.combo.itemData(idx) if idx >= 0 else None

    def refresh(self) -> None:
        """Force un rechargement de la liste des modèles."""
        self._load_models_async()