"""Studio 3D app panel — génération STL depuis l'UI (Volume 35) + section Unreal (V36).

L'onglet 3D consolide : champ description + bouton « ✨ Générer STL » +
liste des modèles générés + aperçu (rendu trimesh → PNG, placeholder sinon).
Tout appel au moteur CAD/LLM tourne dans un thread (l'UI ne gèle jamais) ;
un watchdog réarme le bouton si la génération dépasse la durée max.
Si modules.gaia_3d est bloqué (dépendance manquante, daemon timeout…), on
retourne un message FR clair — jamais de crash de l'UI.
"""
from __future__ import annotations

import threading
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
)

from apps.base import BaseAppPanel
from ui.color_constants import C_MUTED
from ui.studio_flow_bar import attach_studio_flow

# Garde-fous temporels (s) — daemon CAD froid + LLM peuvent être lents.
_WATCHDOG_GENERATE_S = 300  # LLM (180) + daemon CAD (60+60) + marge
_DAEMON_MSG = (
    "Le moteur CAD (CadQuery) ne répond pas. La première génération peut "
    "prendre ~1 minute (chargement d'OCC) ; si l'erreur persiste, vérifiez "
    "que cadquery est installé dans le venv Gaia."
)


class Studio3DPanel(BaseAppPanel):
    APP_ID = "studio3d"
    TITLE = "3D"
    DESCRIPTION = "Génération STL (impression 3D) — moteur CadQuery local."
    ICON = "🧊"

    _generated = pyqtSignal(object)  # résultat génération
    _models = pyqtSignal(object)     # (résultat liste, nom à sélectionner)
    _preview = pyqtSignal(str, str)  # (message d'erreur, chemin PNG ou "")

    def __init__(self, parent=None):
        super().__init__(parent)
        self._busy = False
        self._watchdog = QTimer(self)
        self._watchdog.setSingleShot(True)
        self._watchdog.timeout.connect(self._on_generate_timeout)
        self._generated.connect(self._on_generated)
        self._models.connect(self._on_models)
        self._preview.connect(self._on_preview)
        self._build_ui()
        QTimer.singleShot(0, self._load_models)

    # ── UI ──────────────────────────────────────────────────────────────
    def _build_ui(self) -> None:
        attach_studio_flow(self, "studio3d")
        # — Description / prompt + nom du fichier —
        form_row = QHBoxLayout()
        self.prompt = QLineEdit()
        self.prompt.setPlaceholderText(
            "Ex. : une étagère à 2 niveaux, 80 × 40 × 30 mm, avec des trous de vis"
        )
        self.prompt.returnPressed.connect(self._generate)
        self.name = QLineEdit()
        self.name.setPlaceholderText("Nom du STL (optionnel)")
        self.name.setMaximumWidth(220)
        form_row.addWidget(self.prompt, 1)
        form_row.addWidget(self.name)
        self.body_layout.addLayout(form_row)

        # — Actions STL —
        actions = QHBoxLayout()
        self.generate_btn = QPushButton("✨ Générer STL")
        self.generate_btn.setObjectName("primary")
        self.generate_btn.setToolTip(
            "Génère un fichier STL imprimable à partir de la description"
        )
        self.generate_btn.clicked.connect(self._generate)
        actions.addWidget(self.generate_btn)
        self.refresh_models_btn = QPushButton("↻ Modèles")
        self.refresh_models_btn.setToolTip("Recharger la liste des modèles générés")
        self.refresh_models_btn.clicked.connect(self._load_models)
        actions.addWidget(self.refresh_models_btn)
        actions.addStretch()
        self.body_layout.addLayout(actions)

        # — Liste des modèles générés —
        self.models_list = QListWidget()
        self.models_list.setMaximumHeight(170)
        self.models_list.itemSelectionChanged.connect(self._preview_selected)
        self.add_body_card("📦 Modèles générés", self.models_list)

        # — Aperçu du modèle (rendu trimesh → image, placeholder sinon) —
        self.preview_label = QLabel("🖼 Sélectionnez un modèle pour voir l'aperçu…")
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setMinimumHeight(180)
        self.preview_label.setWordWrap(True)
        self.preview_label.setStyleSheet(
            f"color:{C_MUTED}; background:#101418; border:1px solid #2a3640;"
            "border-radius:8px; padding:8px;"
        )
        self.add_body_card("🖼 Aperçu", self.preview_label)

        # — Impression 3D (STL) — informations —
        self.body_layout.addWidget(QLabel("— Impression 3D (STL) —"))

        # — Unreal Engine × Hermes (Volume 36 — section conservée) —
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
            tooltip_map={
                "📊 Statut UE": "Voir l'état du projet Unreal — si le projet est configuré et accessible",
                "📁 Sources": "Ouvrir le dossier du projet Unreal configuré dans gaia.json",
                "⚙ Générer C++": "Générer les fichiers C++ depuis les Blueprint Unreal du projet",
                "🔍 Revue Hermes": "Lancer une analyse du code C++ généré — vérification et signalement d'erreurs",
                "🔨 Build": "Compiler le projet Unreal via UE4CLI/UE5CLI si configuré",
            },
        )
        self.install_simple_result_area(
            "STL → models/ · Unreal → configurez unreal_project_path dans gaia.json"
        )

    # ── Génération STL (thread + watchdog, l'UI ne gèle jamais) ────────
    def _generate(self) -> None:
        prompt = self.prompt.text().strip()
        if not prompt:
            self.present_result(
                "Génération STL",
                {"ok": False, "error": "Décrivez la pièce à générer (ex. « un cube de 40 mm »)."},
            )
            return
        if self._busy:
            self.set_status("Une génération est déjà en cours…")
            return
        self._busy = True
        self.generate_btn.setEnabled(False)
        self.refresh_models_btn.setEnabled(False)
        self.set_status(
            "Génération STL en cours… (1ʳᵉ fois : démarrage du moteur CAD, patientez)"
        )
        if hasattr(self, "friendly_result"):
            self.friendly_result.setText("⏳ Génération en cours…")
        name = self.name.text().strip() or None
        self._watchdog.start(_WATCHDOG_GENERATE_S * 1000)
        threading.Thread(target=self._run_generate, args=(prompt, name), daemon=True).start()

    def _run_generate(self, prompt: str, name: str | None) -> None:
        try:
            from modules import gaia_3d

            res = gaia_3d.generate(prompt, name=name)
        except Exception as exc:  # module bloqué → erreur FR, jamais de crash
            res = {"ok": False, "error": f"module 3D indisponible : {exc}"}
        try:
            self._generated.emit(res)
        except RuntimeError:
            pass  # panel fermé pendant la génération — on abandonne proprement

    def _on_generated(self, res: dict) -> None:
        self._watchdog.stop()
        self._busy = False
        self.generate_btn.setEnabled(True)
        self.refresh_models_btn.setEnabled(True)
        ok = bool(res.get("ok"))
        if ok:
            self.present_result("Génération STL", res)
            self._load_models(select=res.get("name"))
        else:
            err = str(res.get("error") or "échec inconnu")
            # daemon CAD muet/timeout → message FR explicite
            if "timeout" in err.lower() or "daemon" in err.lower():
                err = _DAEMON_MSG
            self.present_result("Génération STL", {"ok": False, "error": err})
        self.set_status("STL généré ✓" if ok else "Échec de la génération", ok=ok)

    def _on_generate_timeout(self) -> None:
        self._busy = False
        self.generate_btn.setEnabled(True)
        self.refresh_models_btn.setEnabled(True)
        self.set_status("Génération trop longue (timeout)", ok=False)
        if hasattr(self, "friendly_result"):
            self.friendly_result.setText(
                f"⏱ Génération interrompue après {_WATCHDOG_GENERATE_S} s — "
                "le moteur CAD ou l'IA ne répond pas. Réessayez."
            )

    # ── Liste des modèles ───────────────────────────────────────────────
    def _load_models(self, select: str | None = None) -> None:
        def _work() -> None:
            try:
                from modules import gaia_3d

                res = gaia_3d.list_models()
            except Exception as exc:
                res = {"ok": False, "error": str(exc)[:160]}
            try:
                self._models.emit((res, select))
            except RuntimeError:
                pass  # panel fermé pendant le chargement — abandon propre

        threading.Thread(target=_work, daemon=True).start()

    def _on_models(self, payload: tuple) -> None:
        res, select = payload
        if not res.get("ok"):
            self.set_status("Liste des modèles indisponible", ok=False)
            return
        self.models_list.clear()
        for m in res.get("models", []) or []:
            stl = str(m.get("stl", ""))
            item = QListWidgetItem(
                f"{m.get('name')}  —  {round(float(m.get('size_kb', 0)), 1)} Ko"
            )
            item.setData(Qt.ItemDataRole.UserRole, stl)
            item.setToolTip(stl)
            self.models_list.addItem(item)
        count = self.models_list.count()
        self.set_status(
            f"{count} modèle(s) STL généré(s)" if count else "Aucun modèle STL généré"
        )
        if select:
            for i in range(count):
                if str(self.models_list.item(i).data(Qt.ItemDataRole.UserRole)).endswith(
                    str(select) + ".stl"
                ):
                    self.models_list.setCurrentRow(i)
                    break

    # ── Aperçu (rendu trimesh → PNG ; placeholder si indisponible) ─────
    def _preview_selected(self) -> None:
        item = self.models_list.currentItem()
        if item is None:
            return
        stl = item.data(Qt.ItemDataRole.UserRole)
        if not stl:
            return
        self.preview_label.setPixmap(QPixmap())
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setText("⏳ Rendu de l'aperçu…")
        threading.Thread(target=self._run_preview, args=(stl,), daemon=True).start()

    def _run_preview(self, stl: str) -> None:
        try:
            from modules import gaia_3d

            res = gaia_3d.render_preview(stl)
            if res.get("ok"):
                self._preview.emit("", str(res["png"]))
            else:
                self._preview.emit(str(res.get("error", "aperçu indisponible")), "")
        except Exception as exc:
            try:
                self._preview.emit(f"aperçu indisponible : {exc}", "")
            except RuntimeError:
                pass

    def _on_preview(self, err_msg: str, png: str) -> None:
        if png and Path(png).exists():
            pix = QPixmap(png)
            if not pix.isNull():
                scaled = pix.scaled(
                    max(self.preview_label.width(), 320),
                    280,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                self.preview_label.setPixmap(scaled)
                self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                return
        self.preview_label.setPixmap(QPixmap())
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setText(f"🖼 {err_msg or 'Aperçu indisponible pour ce modèle.'}")

    def refresh(self) -> None:
        self._load_models()

    # ── Section Unreal × Hermes (Volume 36) ─────────────────────────────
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
