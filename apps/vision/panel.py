"""Vision app panel — vue simple."""
from __future__ import annotations

from PyQt6.QtWidgets import QFileDialog, QListWidget

from apps.base import BaseAppPanel

try:
    from modules.vision_engine import vision_analyze_image
except ImportError:  # module optionnel : ne casse pas l'UI si absent
    vision_analyze_image = None


class VisionPanel(BaseAppPanel):
    APP_ID = "vision"
    TITLE = "Vision"
    DESCRIPTION = "Caméras USB et détection de présence — locale."
    ICON = "👁"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.camera_list = QListWidget()
        self.camera_list.setMaximumHeight(72)
        self.body_layout.addWidget(self.camera_list)

        self.add_action_row(
            [("📷 Lister caméras", self.refresh), ("👤 Présence", self._presence),
             ("🖼 Analyser image", self._analyze_image)],
            [("Seuil facial", self._threshold), ("Scène cloud", self._scene_hf)],
        )
        self.install_simple_result_area("Utilisez le panneau média en mode simple pour l'aperçu live.")

    def refresh(self) -> None:
        res = self.call_tool("list_cameras")
        self.camera_list.clear()
        if res.get("ok"):
            cams = res.get("result") or res.get("cameras") or []
            if isinstance(cams, dict):
                cams = cams.get("cameras", [])
            for c in cams:
                self.camera_list.addItem(str(c) if not isinstance(c, dict) else c.get("name", str(c)))
        self.present_result("Caméras", res)

    def _presence(self) -> None:
        self.present_result("Présence", self.call_tool("get_status"))

    def _threshold(self) -> None:
        self.present_result("Seuil", self.call_tool("recommended_threshold"))

    def _scene_hf(self) -> None:
        self.present_result(
            "Description cloud (opt-in)",
            self.call_tool("hf_scene_describe", image_path="", question="Décris la scène"),
        )

    def _analyze_image(self) -> None:
        """Pipeline V66 (image->analyse) : choisit une image et l'analyse."""
        if vision_analyze_image is None:
            self.present_result(
                "Analyse image",
                {"ok": False, "error": "module vision_engine indisponible"},
            )
            return
        path, _ = QFileDialog.getOpenFileName(
            self, "Choisir une image", "", "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        if not path:
            return
        res = vision_analyze_image(path, model="gemma3-4b-vision")
        if res.get("ok"):
            self.present_result("Analyse image", res)
        else:
            self.present_result("Analyse image — erreur", res)
