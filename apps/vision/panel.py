"""Vision app panel — vue simple."""
from __future__ import annotations

import os

from PyQt6.QtWidgets import QFileDialog, QListWidget

from apps.base import BaseAppPanel

try:
    from modules.vision_engine import vision_analyze_image
except ImportError:  # module optionnel : ne casse pas l'UI si absent
    vision_analyze_image = None

try:
    from ui.frigate_dashboard import FrigateDashboardWidget
except ImportError:
    FrigateDashboardWidget = None  # type: ignore[misc, assignment]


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

        if FrigateDashboardWidget is not None:
            use_poller = os.environ.get("GAIA_FRIGATE_BACKEND", "").strip().lower() != "sim"
            self._frigate_dash = FrigateDashboardWidget(
                width=480,
                height=360,
                use_eventbus=True,
                use_poller=use_poller,
                parent=self,
            )
            self.body_layout.addWidget(self._frigate_dash)

        self.add_action_row(
            [("📷 Lister caméras", self.refresh), ("👤 Présence", self._presence),
             ("🖼 Analyser image", self._analyze_image),
             ("🔍 Reconnaître visage", self._recognize_face),
             ("🔗 Vérifier identité", self._verify_face)],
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

    # ── V62 (UniFace) : reconnaissance faciale branchée dans le panneau Vision ──
    def _face_uniface(self):
        """Import paresseux de face_uniface (ne casse pas l'UI si absent)."""
        try:
            from modules.face_uniface import detect, get_embedding
            return detect, get_embedding
        except Exception as e:
            return None, f"face_uniface indisponible: {e}"

    def _recognize_face(self) -> None:
        """Détecte + extrait l'embedding d'un visage (UniFace si dispo, sinon sim)."""
        detect, get_embedding = self._face_uniface()
        if detect is None:
            self.present_result("Reconnaître visage", {"ok": False, "error": get_embedding})
            return
        path, _ = QFileDialog.getOpenFileName(
            self, "Choisir une image", "", "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        if not path:
            return
        det = detect(path)
        if not det.get("ok"):
            self.present_result("Reconnaître visage — erreur", det)
            return
        emb = get_embedding(path)
        out = {
            "ok": True,
            "source": emb.get("source"),
            "boxes": det.get("boxes"),
            "face_count": det.get("face_count"),
            "embedding_dim": len(emb.get("embedding") or []),
        }
        self.present_result("Reconnaître visage", out)

    def _verify_face(self) -> None:
        """Vérifie si deux images sont la même personne (similarité cosinus)."""
        detect, get_embedding = self._face_uniface()
        if detect is None:
            self.present_result("Vérifier identité", {"ok": False, "error": get_embedding})
            return
        p1, _ = QFileDialog.getOpenFileName(
            self, "Image de référence", "", "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        if not p1:
            return
        p2, _ = QFileDialog.getOpenFileName(
            self, "Image à comparer", "", "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        if not p2:
            return
        try:
            from modules.face_uniface import verify
            res = verify(p1, p2, threshold=0.5)
            self.present_result("Vérifier identité", res)
        except Exception as e:
            self.present_result("Vérifier identité — erreur", {"ok": False, "error": str(e)[:200]})
