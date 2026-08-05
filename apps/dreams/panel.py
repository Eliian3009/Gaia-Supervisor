"""Dreams app panel."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel, json_dumps


class DreamsPanel(BaseAppPanel):
    APP_ID = "dreams"
    TITLE = "Rêves"
    DESCRIPTION = "Cycle onirique de Gaia, historique et illustration locale."
    ICON = "💭"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._last_text = ""
        self._build_ui()

    def _build_ui(self) -> None:
        row = QHBoxLayout()
        for label, handler in [
            ("Rêver", self._cycle),
            ("Dernier", self._last),
            ("Historique", self._all),
            ("Illustrer", self._illustrate),
            ("Image HF", self._image_hf),
            ("Édit HF", self._edit_hf),
        ]:
            btn = QPushButton(label)
            btn.clicked.connect(handler)
            row.addWidget(btn)
        self.body_layout.addLayout(row)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.body_layout.addWidget(self.output, 1)

    def refresh(self) -> None:
        self._last()

    def _show(self, title: str, res: dict) -> None:
        data = res.get("result") if res.get("ok") else res
        if isinstance(data, dict):
            self._last_text = data.get("text", self._last_text)
        self.output.setPlainText(json_dumps(res))
        self.set_status(title, bool(res.get("ok")))

    def _cycle(self) -> None:
        self._show("Cycle rêve", self.call_tool("dream_cycle"))

    def _last(self) -> None:
        self._show("Dernier rêve", self.call_tool("dream_last"))

    def _all(self) -> None:
        self._show("Historique rêves", self.call_tool("dream_all", limit=10))

    def _illustrate(self) -> None:
        text = self._last_text or self.output.toPlainText()[:500]
        self._show("Illustration rêve", self.call_tool("illustrate", text=text))

    def _image_hf(self) -> None:
        text = self._last_text or self.output.toPlainText()[:500]
        self._show(
            "Image HF (opt-in)",
            self.call_tool("hf_image_gen", prompt=text or "Illustration onirique Gaia"),
        )

    def _edit_hf(self) -> None:
        self._show(
            "Édit HF (opt-in)",
            self.call_tool("hf_image_edit", image_path="", prompt="Améliorer l'illustration du rêve"),
        )

