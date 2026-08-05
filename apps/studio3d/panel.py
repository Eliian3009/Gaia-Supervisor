"""3D Studio app panel."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLineEdit, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel, json_dumps


class Studio3DPanel(BaseAppPanel):
    APP_ID = "studio3d"
    TITLE = "Studio 3D"
    DESCRIPTION = "Génération de pièces STL via gaia_3d.generate."
    ICON = "🧊"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        row = QHBoxLayout()
        self.prompt = QLineEdit()
        self.prompt.setPlaceholderText("Décris la pièce 3D à générer")
        self.prompt.returnPressed.connect(self._generate)
        row.addWidget(self.prompt, 1)
        self.name = QLineEdit()
        self.name.setPlaceholderText("nom optionnel")
        row.addWidget(self.name)
        btn = QPushButton("Générer STL")
        btn.clicked.connect(self._generate)
        row.addWidget(btn)
        mesh_hf = QPushButton("Mesh HF")
        mesh_hf.clicked.connect(self._mesh_hf)
        row.addWidget(mesh_hf)
        self.body_layout.addLayout(row)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.body_layout.addWidget(self.output, 1)

    def _generate(self) -> None:
        res = self.call_tool("generate", prompt=self.prompt.text().strip(), name=self.name.text().strip() or None)
        self.output.setPlainText(json_dumps(res))
        self.set_status("Génération STL", bool(res.get("ok")))

    def _mesh_hf(self) -> None:
        res = self.call_tool("hf_mesh_3d", image_path="")
        self.output.setPlainText(json_dumps(res))
        self.set_status("Mesh HF (opt-in)", bool(res.get("ok")))

