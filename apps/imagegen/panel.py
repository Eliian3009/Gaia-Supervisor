"""apps/imagegen/panel.py — Panneau de génération d'images (qualité maximale).

Expose les contrôles de qualité (inspirés A1111/Forge/Fooocus + recherche
GitHub/Hugging Face) :
  - prompt libre
  - 5 PRESETS de style (cinema / photo / oneirique / esquisse / 3D)
  - enrichissement auto du prompt via LLM local (huihui-4:8b, offline-safe)
  - negative prompt (anti-défauts)
  - seed (verrouillable pour reproductibilité / variante)
  - résolution (512 / 768 / 1024)

Appelle modules.image_gen.generate() (qui branche image_quality) dans un
thread pour ne pas geler l'UI. Le résultat remonte automatiquement dans le
panneau Live Creations via le bus creations_bus.
"""
from __future__ import annotations

import random
import threading
from pathlib import Path

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from apps.base import BaseAppPanel
from ui.color_constants import C_MUTED


class ImageGenPanel(BaseAppPanel):
    APP_ID = "imagegen"
    TITLE = "Génération d'images"
    DESCRIPTION = "Images locales haute qualité — presets, seed, enrichissement LLM."
    ICON = "🖼"

    _generated = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("imagegen_panel")
        self._build_ui()
        self._generated.connect(self._on_generated)

    def _build_ui(self) -> None:
        controls = QWidget()
        root = QVBoxLayout(controls)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(8)

        root.addWidget(QLabel("Prompt"))
        self.prompt = QPlainTextEdit()
        self.prompt.setPlaceholderText("Décrivez l'image souhaitée (fr ou en)…")
        self.prompt.setMaximumHeight(70)
        root.addWidget(self.prompt)

        root.addWidget(QLabel("Style"))
        self.preset = QComboBox()
        try:
            from modules.image_quality import PRESETS

            self.preset.addItem("Aucun", None)
            for key, value in PRESETS.items():
                self.preset.addItem(value["label"], key)
        except Exception:
            self.preset.addItem("Aucun", None)
        root.addWidget(self.preset)

        opt = QHBoxLayout()
        self.enrich = QCheckBox("Enrichir le prompt (LLM)")
        self.enrich.setChecked(True)
        opt.addWidget(self.enrich)
        self.lock_seed = QCheckBox("Seed fixe")
        self.lock_seed.setChecked(False)
        opt.addWidget(self.lock_seed)
        root.addLayout(opt)

        opt2 = QHBoxLayout()
        opt2.addWidget(QLabel("Seed"))
        self.seed = QSpinBox()
        self.seed.setRange(-1, 2147483647)
        self.seed.setValue(-1)
        self.seed.setSpecialValueText("aléatoire")
        opt2.addWidget(self.seed)
        opt2.addWidget(QLabel("Résolution"))
        self.reso = QComboBox()
        self.reso.addItems(["512", "768", "1024"])
        self.reso.setCurrentText("512")
        opt2.addWidget(self.reso)
        root.addLayout(opt2)

        root.addWidget(QLabel("Negative prompt (optionnel)"))
        self.neg = QLineEdit()
        self.neg.setPlaceholderText("laissé vide = anti-défauts par défaut")
        root.addWidget(self.neg)

        btns = QHBoxLayout()
        self.btn_gen = QPushButton("Générer")
        self.btn_gen.setObjectName("primary")
        self.btn_gen.clicked.connect(self._on_generate)
        self.btn_gen.setToolTip("Generer une image depuis le prompt (LLM local enrichi)")
        btns.addWidget(self.btn_gen)
        self.btn_variant = QPushButton("Variante (seed +1)")
        self.btn_variant.setToolTip('Variante : meme prompt, seed +1')
        self.btn_variant.clicked.connect(self._on_variant)
        btns.addWidget(self.btn_variant)
        self.btn_clear = QPushButton("Effacer prompt")
        self.btn_clear.setToolTip('Effacer le prompt texte')
        self.btn_clear.clicked.connect(lambda: self.prompt.clear())
        btns.addWidget(self.btn_clear)
        root.addLayout(btns)

        self.status = QLabel("Prêt")
        self.status.setObjectName("muted")
        self.status.setStyleSheet(f"color:{C_MUTED}; font-size:10px;")
        root.addWidget(self.status)

        self.add_expert_section(controls, "Options de génération")
        self.add_action_row(
            [("Générer", self._on_generate), ("Variante", self._on_variant)],
            [("Effacer prompt", lambda: self.prompt.clear())],
            tooltip_map={
                "Générer": "Générer une image depuis le prompt",
                "Variante": "Créer une variante (seed +1, même prompt)",
                "Effacer prompt": "Effacer le texte du prompt",
            },
        )
        self.install_simple_result_area("Décrivez une image puis cliquez « Générer ».")

    def refresh(self) -> None:
        try:
            from modules.gaia_rust_bridge import create_status

            st = create_status()
            if st.get("ok"):
                avail = bool(st.get("available"))
                backend = st.get("backend", "?")
                detail = st.get("detail") or ""
                if avail:
                    self.status.setText(f"ComfyUI en ligne ({backend})")
                else:
                    self.status.setText(
                        f"ComfyUI NON DISPONIBLE ({backend})"
                        + (f" — {detail}" if detail else "")
                    )
                return
        except Exception:
            pass
        self.status.setText("Prêt")

    def _payload(self) -> dict:
        reso = int(self.reso.currentText())
        seed = self.seed.value()
        if self.lock_seed.isChecked() and seed < 0:
            seed = random.randint(0, 2147483647)
            self.seed.setValue(seed)
        return {
            "text": self.prompt.toPlainText().strip(),
            "preset": self.preset.currentData(),
            "enrich": self.enrich.isChecked(),
            "negative_prompt": self.neg.text().strip() or None,
            "seed": seed,
            "width": reso,
            "height": reso,
        }

    def _on_generate(self) -> None:
        text = self.prompt.toPlainText().strip()
        if not text:
            self.status.setText("⚠ Prompt vide")
            self.present_result("Génération", {"ok": False, "error": "Prompt vide"})
            return
        self.btn_gen.setEnabled(False)
        self.status.setText("Génération en cours…")
        payload = self._payload()
        threading.Thread(target=self._run, args=(payload,), daemon=True).start()

    def _on_variant(self) -> None:
        text = self.prompt.toPlainText().strip()
        if not text:
            self.status.setText("⚠ Prompt vide")
            self.present_result("Variante", {"ok": False, "error": "Prompt vide"})
            return
        payload = self._payload()
        if payload["seed"] is None or payload["seed"] < 0:
            payload["seed"] = random.randint(0, 2147483647)
            self.seed.setValue(payload["seed"])
        payload["seed"] = (payload["seed"] + 1) % 2147483647
        self.seed.setValue(payload["seed"])
        self.btn_gen.setEnabled(False)
        self.status.setText("Variante en cours…")
        threading.Thread(target=self._run, args=(payload,), daemon=True).start()

    def _run(self, payload: dict) -> None:
        try:
            from modules import image_gen

            res = image_gen.generate(
                text=payload["text"],
                preset=payload["preset"],
                enrich=payload["enrich"],
                negative_prompt=payload["negative_prompt"],
                seed=payload["seed"],
                width=payload["width"],
                height=payload["height"],
            )
        except Exception as exc:
            res = {"ok": False, "error": str(exc)[:200]}
        self._generated.emit(res)

    def _on_generated(self, res: dict) -> None:
        self.btn_gen.setEnabled(True)
        if res.get("ok"):
            img = res.get("img", "")
            self.status.setText(
                f"✓ {Path(img).name} — {res.get('model', '')} "
                f"{res.get('seconds', '?')}s, seed={res.get('seed', '?')}"
            )
        else:
            self.status.setText("✗ " + str(res.get("error", "échec")))
        self.present_result("Génération d'image", res)
