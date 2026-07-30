"""apps/studio3d/panel.py — Génération STL via gaia_3d (CadQuery optionnel)."""
from __future__ import annotations

from PyQt6.QtWidgets import (
    QLineEdit, QPushButton, QHBoxLayout, QPlainTextEdit, QListWidget,
)

from apps.base import BaseAppPanel


class Studio3DPanel(BaseAppPanel):
    APP_ID = "studio3d"
    APP_TITLE = "Studio 3D"
    APP_DESCRIPTION = "Prompt → pièce STL (CadQuery). Dégradé gracieux si CAD absent."
    APP_ICON = "🧊"

    def build_ui(self):
        self.prompt = QLineEdit()
        self.prompt.setPlaceholderText("ex: support téléphone inclinable 60mm, trou M3")
        self.prompt.returnPressed.connect(self._generate)
        self.body_layout.addWidget(self.prompt)

        row = QHBoxLayout()
        btn = QPushButton("✨ Générer STL")
        btn.setObjectName("primary")
        btn.clicked.connect(self._generate)
        row.addWidget(btn)
        btn_list = QPushButton("📂 Modèles")
        btn_list.clicked.connect(self._list_models)
        row.addWidget(btn_list)
        self.body_layout.addLayout(row)

        self.out = QPlainTextEdit()
        self.out.setReadOnly(True)
        self.body_layout.addWidget(self.out, 1)

        self.listw = QListWidget()
        self.listw.setMaximumHeight(120)
        self.body_layout.addWidget(self.listw)
        self._list_models()

    def refresh(self):
        self._list_models()

    def _generate(self):
        p = self.prompt.text().strip()
        if not p:
            self.set_status("Écris un prompt d'abord", error=True)
            return
        self.out.setPlainText("⏳ Génération en cours…")
        self.set_status("Génération…")
        # Check CadQuery availability for graceful message
        try:
            import cadquery  # noqa: F401
        except Exception:
            self.out.setPlainText(
                "⚠ CadQuery non installé — génération impossible ici.\n"
                "Installe cadquery sur le nœud puissance, ou utilise /api/3d/generate."
            )
            self.set_status("CadQuery absent", error=True)
            # still try generate — module may return structured err
        r = self.call_tool("generate", prompt=p)
        if isinstance(r, dict) and r.get("ok") is False:
            self.out.setPlainText("❌ " + str(r.get("error", r))[:400])
            self.set_status(str(r.get("error", "échec"))[:120], error=True)
            return
        data = r.get("result", r) if isinstance(r, dict) else r
        if isinstance(data, dict) and data.get("ok") is False:
            self.out.setPlainText("❌ " + str(data.get("error", data))[:400])
            self.set_status(str(data.get("error", "échec"))[:120], error=True)
            return
        self.out.setPlainText(self.fmt_json(data))
        self.set_status("STL généré" if isinstance(data, dict) and data.get("ok", True) else "Terminé")
        self._list_models()

    def _list_models(self):
        self.listw.clear()
        try:
            import gaia_3d
            r = gaia_3d.list_models()
            models = r.get("models", []) if isinstance(r, dict) else []
            for m in models:
                self.listw.addItem(f"{m.get('name')} ({m.get('size_kb')} Ko)")
            self.set_status(f"{len(models)} modèle(s)")
        except Exception as e:
            self.listw.addItem(f"(liste indisponible: {e})")
            self.set_status(str(e), error=True)
