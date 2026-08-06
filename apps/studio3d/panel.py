"""Studio 3D app panel — vue simple."""
from __future__ import annotations

from PyQt6.QtWidgets import QFormLayout, QLineEdit

from apps.base import BaseAppPanel


class Studio3DPanel(BaseAppPanel):
    APP_ID = "studio3d"
    TITLE = "3D"
    DESCRIPTION = "Décrivez un objet → fichier STL pour impression 3D."
    ICON = "🧊"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        form = QFormLayout()
        self.prompt = QLineEdit()
        self.prompt.setPlaceholderText("Une tasse, une étagère murale…")
        self.name = QLineEdit()
        self.name.setPlaceholderText("Nom du fichier (optionnel)")
        form.addRow("Description :", self.prompt)
        form.addRow("Fichier :", self.name)
        self.body_layout.addLayout(form)

        self.add_action_row(
            [("🧊 Générer STL", self._generate)],
            [("Mesh cloud", self._mesh_hf)],
        )
        self.install_simple_result_area("Le fichier .stl sera enregistré dans le dossier models/.")

    def refresh(self) -> None:
        pass

    def _generate(self) -> None:
        res = self.call_tool(
            "generate",
            prompt=self.prompt.text().strip(),
            name=self.name.text().strip() or None,
        )
        self.present_result("Génération STL", res)

    def _mesh_hf(self) -> None:
        self.present_result("Mesh cloud (opt-in)", self.call_tool("hf_mesh_3d", image_path=""))
