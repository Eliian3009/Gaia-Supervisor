"""Dreams app panel — vue simple : Rêver · Dernier · Illustrer."""
from __future__ import annotations

from apps.base import BaseAppPanel


class DreamsPanel(BaseAppPanel):
    APP_ID = "dreams"
    TITLE = "Rêves"
    DESCRIPTION = "Rêves de Gaia — texte onirique et illustration locale."
    ICON = "💭"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._last_text = ""
        self._build_ui()

    def _build_ui(self) -> None:
        self.add_action_row(
            [("✨ Rêver", self._cycle), ("📖 Dernier", self._last), ("🖼 Illustrer", self._illustrate)],
            [("Historique", self._all), ("Image HF", self._image_hf), ("Édit HF", self._edit_hf)],
            tooltip_map={
                "✨ Rêver": "Lancer un cycle onirique (rêve)",
                "📖 Dernier": "Afficher le dernier rêve",
                "🖼 Illustrer": "Illustrer le dernier rêve en image",
                "Historique": "Afficher l'historique des rêves",
                "Image HF": "Générer une image via Hugging Face",
                "Édit HF": "Éditer l'image via Hugging Face",
            },
        )
        self.install_simple_result_area("Cliquez « Rêver » pour lancer un cycle onirique.")

    def refresh(self) -> None:
        self._last()

    def _capture_text(self, res: dict) -> None:
        data = res.get("result") if res.get("ok") else res
        if isinstance(data, dict):
            self._last_text = data.get("text", self._last_text)

    def _cycle(self) -> None:
        res = self.call_tool("dream_cycle")
        self._capture_text(res)
        try:
            from modules.gaia_rust_bridge import dream_seed

            rust = dream_seed(self._last_text or "rêve")
            if rust.get("ok"):
                res = {**res, "rust_dream": rust.get("dream"), "rust_backend": rust.get("backend")}
        except Exception:
            pass
        self.present_result("Nouveau rêve", res)

    def _last(self) -> None:
        res = self.call_tool("dream_last")
        self._capture_text(res)
        self.present_result("Dernier rêve", res)

    def _all(self) -> None:
        res = self.call_tool("dream_all", limit=10)
        self.present_result("Historique", res)

    def _illustrate(self) -> None:
        text = self._last_text or ""
        res = self.call_tool("illustrate", text=text)
        self.present_result("Illustration", res)

    def _image_hf(self) -> None:
        text = self._last_text or "Illustration onirique Gaia"
        res = self.call_tool("hf_image_gen", prompt=text)
        self.present_result("Image cloud (opt-in)", res)

    def _edit_hf(self) -> None:
        res = self.call_tool("hf_image_edit", image_path="", prompt="Améliorer l'illustration")
        self.present_result("Édition cloud (opt-in)", res)
