"""Studio 3D app panel — STL + Unreal Engine (Hermes)."""
from __future__ import annotations

from PyQt6.QtWidgets import QFormLayout, QLineEdit, QLabel

from apps.base import BaseAppPanel


class Studio3DPanel(BaseAppPanel):
    APP_ID = "studio3d"
    TITLE = "3D"
    DESCRIPTION = "STL (impression) et Unreal Engine 5 via Hermes."
    ICON = "🧊"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        form = QFormLayout()
        self.prompt = QLineEdit()
        self.prompt.setPlaceholderText("Une tasse, une étagère… ou « Actor qui tourne sur Z »")
        self.name = QLineEdit()
        self.name.setPlaceholderText("Nom fichier STL ou classe UE")
        form.addRow("Description :", self.prompt)
        form.addRow("Fichier / classe :", self.name)
        self.body_layout.addLayout(form)

        self.body_layout.addWidget(QLabel("— Impression 3D (STL) —"))
        self.add_action_row(
            [("🧊 Générer STL", self._generate)],
            [("Mesh cloud", self._mesh_hf)],
        )

        self.body_layout.addWidget(QLabel("— Unreal Engine × Hermes —"))
        self.add_action_row(
            [
                ("📊 Statut UE", self._unreal_status),
                ("📁 Sources", self._unreal_sources),
                ("⚙ Générer C++", self._unreal_gen),
            ],
            [
                ("🔍 Revue Hermes", self._hermes_review),
                ("🔨 Build", self._unreal_build),
            ],
        )
        self.install_simple_result_area(
            "STL → models/ · Unreal → configure unreal_project_path dans gaia.json"
        )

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

    def _unreal_status(self) -> None:
        self.present_result("Unreal", self.call_tool("unreal_status"))

    def _unreal_sources(self) -> None:
        self.present_result("Sources UE", self.call_tool("unreal_list_source"))

    def _unreal_gen(self) -> None:
        prompt = self.prompt.text().strip()
        if not prompt:
            self.present_result("Unreal C++", {"ok": False, "error": "Décrivez l'Actor ou Component"})
            return
        self.present_result(
            "Génération C++",
            self.call_tool(
                "unreal_generate_cpp",
                prompt=prompt,
                class_name=self.name.text().strip(),
            ),
        )

    def _hermes_review(self) -> None:
        gen = self.call_tool(
            "unreal_generate_cpp",
            prompt=self.prompt.text().strip() or "Actor rotatif simple",
            class_name=self.name.text().strip(),
        )
        if not gen.get("ok"):
            self.present_result("Hermes × Unreal", gen)
            return
        review = self.call_tool(
            "hermes_review_unreal",
            code=gen.get("code", ""),
            context=self.prompt.text().strip(),
        )
        self.present_result(
            "Revue Hermes",
            {"ok": review.get("ok"), "generated": gen.get("code", "")[:800], **review},
        )

    def _unreal_build(self) -> None:
        self.present_result("Build Unreal", self.call_tool("unreal_build"))
