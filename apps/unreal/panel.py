"""apps/unreal/panel.py — Onglet « Unreal Engine × Hermes » (Volume 36).

Pilote Unreal Engine 5 depuis Gaia-Opal, via modules.unreal_bridge :
  - Statut du pont : projet, éditeur ouvert ?, Remote Control, moteur
  - Génération C++ (Ollama local, unreal_generate_cpp)
  - Revue Hermes (hermes_review_unreal)
  - Écriture Trust=0 : validation humaine EXPLICITE avant écriture
  - Compilation UBT (unreal_build) et commandes éditeur (PIE)

Règles :
  - Aucun chemin / port / IP en dur : tout vient de gaia.json (gc.cfg).
  - Appels longs dans un thread daemon — l'UI ne gèle jamais.
  - Aucune écriture automatique : le bouton « Valider & écrire » demande
    une confirmation QMessageBox (Trust=0) avant unreal_write_source.
"""
from __future__ import annotations

import importlib
import threading

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from apps.base import BaseAppPanel, json_dumps
from ui.studio_flow_bar import attach_studio_flow
from ui.color_constants import C_ACCENT, C_MUTED


class UnrealPanel(BaseAppPanel):
    APP_ID = "unreal"
    TITLE = "Unreal Engine × Hermes"
    DESCRIPTION = "Pilotage Unreal Engine 5 — génération C++, build, Trust=0."
    ICON = "🎮"

    # Résultats des threads → slot principal (Qt auto-queue).
    _worker_result = pyqtSignal(str, dict)  # (kind, result)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._buttons: dict[str, QPushButton] = {}
        self._busy: set[str] = set()
        self._last_build: bool | None = None
        self._worker_result.connect(self._on_worker_result)
        self._build_ui()

    # ── helpers ─────────────────────────────────────────────────
    @staticmethod
    def _bridge():
        """Import paresseux du pont — chargé uniquement à l'usage."""
        return importlib.import_module("modules.unreal_bridge")

    def _spawn(self, kind: str, fn) -> None:
        """Exécute `fn` (appel bridge) dans un thread daemon — UI fluide."""
        if kind in self._busy:
            return
        self._busy.add(kind)
        btn = self._buttons.get(kind)
        if btn is not None:
            btn.setEnabled(False)

        def _target():
            try:
                res = fn()
            except Exception as exc:  # jamais d'exception vers l'UI en direct
                res = {"ok": False, "error": str(exc)[:200], "code": "panel_exception"}
            self._worker_result.emit(kind, res)

        threading.Thread(target=_target, daemon=True).start()

    def _button(self, kind: str, label: str, handler, primary: bool = False) -> QPushButton:
        btn = QPushButton(label)
        if primary:
            btn.setObjectName("primary")
        btn.clicked.connect(handler)
        btn.setToolTip("Action du panel Unreal Engine")
        self._buttons[kind] = btn
        return btn

    @staticmethod
    def _labeled(text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setStyleSheet(f"color:{C_ACCENT}; font-size:11px; font-weight:600;")
        return lbl

    # ── UI ──────────────────────────────────────────────────────
    def _build_ui(self) -> None:
        attach_studio_flow(self, "unreal")
        # --- Statut du pont ---
        st = QWidget()
        lay = QVBoxLayout(st)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)
        self.status_text = QLabel(
            "Cliquez « Statut Unreal » pour interroger le pont (projet, éditeur, Remote Control)."
        )
        self.status_text.setWordWrap(True)
        self.status_text.setObjectName("friendly_result")
        lay.addWidget(self.status_text)
        row = QHBoxLayout()
        row.addWidget(self._button("status", "📡 Statut Unreal", self._status, primary=True))
        row.addStretch()
        lay.addLayout(row)
        self.add_body_card("📡 Statut du pont Unreal", st)

        # --- Workflow Trust=0 : génération → revue → validation → écriture ---
        wf = QWidget()
        wl = QVBoxLayout(wf)
        wl.setContentsMargins(0, 0, 0, 0)
        wl.setSpacing(8)

        wl.addWidget(self._labeled("Prompt (description du C++ UE5 souhaité)"))
        self.prompt = QPlainTextEdit()
        self.prompt.setPlaceholderText(
            "Ex : Créer un Actor « InteractifDoor » qui s'ouvre quand le joueur approche (UCLASS, UPROPERTY…)."
        )
        self.prompt.setMaximumHeight(70)
        wl.addWidget(self.prompt)

        opts = QHBoxLayout()
        opts.addWidget(QLabel("Classe :"))
        self.class_name = QLineEdit()
        self.class_name.setPlaceholderText("optionnel — ex : AInteractifDoor")
        opts.addWidget(self.class_name, 1)
        opts.addWidget(QLabel("Fichier :"))
        self.file_kind = QComboBox()
        self.file_kind.addItems(["header (.h)", "cpp (.cpp)"])
        opts.addWidget(self.file_kind)
        wl.addLayout(opts)

        gen_row = QHBoxLayout()
        gen_row.addWidget(self._button("generate", "🤖 Générer C++", self._generate, primary=True))
        gen_row.addWidget(self._button("review", "🛡 Revue Hermes", self._review))
        gen_row.addStretch()
        wl.addLayout(gen_row)

        wl.addWidget(self._labeled("Code généré — révisable à la main avant écriture"))
        self.code_editor = QPlainTextEdit()
        self.code_editor.setPlaceholderText("Le code C++ généré apparaîtra ici (éditable).")
        self.code_editor.setMaximumHeight(180)
        self.code_editor.setStyleSheet("font-family:Consolas, monospace; font-size:11px;")
        wl.addWidget(self.code_editor)

        wl.addWidget(self._labeled("Revue Hermes"))
        self.review_output = QPlainTextEdit()
        self.review_output.setReadOnly(True)
        self.review_output.setPlaceholderText(
            "La revue du code (problèmes, risques compile, suggestions UE5) apparaîtra ici."
        )
        self.review_output.setMaximumHeight(110)
        self.review_output.setStyleSheet("font-family:Consolas, monospace; font-size:11px;")
        wl.addWidget(self.review_output)

        wl.addWidget(self._labeled("Fichier cible (relatif au projet, sous Source/)"))
        self.target_path = QLineEdit()
        self.target_path.setPlaceholderText("Source/<Module>/<Fichier>.h")
        wl.addWidget(self.target_path)

        write_row = QHBoxLayout()
        write_row.addWidget(self._button("write", "✅ Valider & écrire", self._write, primary=True))
        write_row.addWidget(self._button("refuse", "✖ Refuser", self._refuse))
        write_row.addStretch()
        wl.addLayout(write_row)
        hint = QLabel(
            "Trust=0 : aucune écriture automatique — validation humaine exigée avant l'enregistrement."
        )
        hint.setWordWrap(True)
        hint.setStyleSheet(f"color:{C_MUTED}; font-size:10px;")
        wl.addWidget(hint)
        self.add_body_card("🛠 Workflow Trust=0 — générer → revoir → valider → écrire", wf)

        # --- Build & éditeur ---
        bd = QWidget()
        bl = QVBoxLayout(bd)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.setSpacing(8)
        brow = QHBoxLayout()
        brow.addWidget(self._button("build", "🔨 Compiler (UBT)", self._build, primary=True))
        brow.addWidget(self._button("pie", "▶ PIE", self._pie))
        brow.addWidget(self._button("quitpie", "⏹ Quitter PIE", self._quit_pie))
        brow.addStretch()
        bl.addLayout(brow)
        blabel = QLabel(
            "Compilation via UnrealBuildTool ; la sortie (tail) s'affiche dans « Résultat »."
        )
        blabel.setWordWrap(True)
        blabel.setStyleSheet(f"color:{C_MUTED}; font-size:10px;")
        bl.addWidget(blabel)
        self.add_body_card("🔨 Build & éditeur", bd)

        self.install_simple_result_area("Résultat du statut, de la génération, de la revue ou du build.")

    # ── actions ─────────────────────────────────────────────────
    def refresh(self) -> None:
        """Rafraîchit le statut du pont (bouton ↻ du header)."""
        self._status()

    def _status(self) -> None:
        ub = self._bridge()
        self._spawn("status", ub.unreal_status)

    def _generate(self) -> None:
        prompt = self.prompt.toPlainText().strip()
        if not prompt:
            self.set_status("Prompt vide — décrivez d'abord le code C++ à générer.", False)
            return
        kind = "header" if self.file_kind.currentIndex() == 0 else "cpp"
        ub = self._bridge()
        class_name = self.class_name.text().strip()

        def _gen():
            return ub.unreal_generate_cpp(prompt, class_name=class_name, file_kind=kind)

        self._spawn("generate", _gen)

    def _review(self) -> None:
        code = self.code_editor.toPlainText()
        if not code.strip():
            self.set_status("Aucun code à relire — générez du C++ d'abord.", False)
            return
        context = self.prompt.toPlainText().strip()
        ub = self._bridge()
        self._spawn("review", lambda: ub.hermes_review_unreal(code, context=context))

    def _write(self) -> None:
        """Écriture Trust=0 : confirmation humaine explicite avant l'appel."""
        code = self.code_editor.toPlainText()
        path = self.target_path.text().strip()
        if not code.strip():
            self.set_status("Aucun code — générez d'abord (ou saisissez-le).", False)
            return
        if not path:
            self.set_status("Chemin cible manquant — renseignez le fichier sous Source/.", False)
            return
        confirm = QMessageBox.question(
            self,
            "Trust=0 — Écriture source",
            f"Écrire le code dans le projet Unreal ?\n\nFichier : {path}\n\n"
            "Cette action modifie un fichier source réel (après revue Hermes).\n"
            "Voulez-vous continuer ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if confirm != QMessageBox.StandardButton.Yes:
            self.set_status("Écriture refusée — aucun fichier modifié.", None)
            return
        ub = self._bridge()
        self._spawn("write", lambda: ub.unreal_write_source(path, code, confirm=True))

    def _refuse(self) -> None:
        """Validation négative — écarte le code sans rien écrire."""
        self.code_editor.clear()
        self.set_status("Validation refusée — code écarté, aucun fichier écrit.", None)

    def _build(self) -> None:
        ub = self._bridge()
        self._spawn("build", ub.unreal_build)

    def _pie(self) -> None:
        ub = self._bridge()
        self._spawn("pie", lambda: ub.unreal_editor_command("pieworld"))

    def _quit_pie(self) -> None:
        ub = self._bridge()
        self._spawn("quitpie", lambda: ub.unreal_editor_command("exit"))

    # ── résultats (slot principal) ───────────────────────────────
    def _on_worker_result(self, kind: str, res: dict) -> None:
        self._busy.discard(kind)
        btn = self._buttons.get(kind)
        if btn is not None:
            btn.setEnabled(True)
        handler = {
            "status": self._on_status,
            "generate": self._on_generated,
            "review": self._on_reviewed,
            "write": self._on_written,
            "build": self._on_built,
            "pie": self._on_editor_cmd,
            "quitpie": self._on_editor_cmd,
        }.get(kind)
        if handler:
            handler(res)

    def _on_status(self, res: dict) -> None:
        if not res.get("ok"):
            self.present_result("Statut Unreal", res)
            return
        summary = self._status_summary(res)
        self.friendly_result.setText(summary)
        self.detail_output.setPlainText(json_dumps(res))
        self.set_status("Statut Unreal", True)
        self.emit_preview("Statut Unreal\n" + summary)

    def _status_summary(self, res: dict) -> str:
        lines = []
        if res.get("backend") == "sim":
            lines.append("🧪 Mode SIM — aucun projet Unreal configuré.")
            lines.append("Configurez unreal_project_path dans gaia.json (ou GAIA_UNREAL_BACKEND=real).")
            return "\n".join(lines)
        lines.append(f"📁 Projet : {res.get('project_name') or res.get('project') or 'inconnu'}")
        if res.get("remote_control"):
            lines.append("🟢 Éditeur ouvert — Remote Control actif")
            url = res.get("remote_control_url")
            if url:
                lines.append(f"🔌 Port Remote Control : {url}")
        else:
            lines.append("🔴 Éditeur non détecté (Remote Control injoignable)")
            hint = res.get("setup_hint")
            if hint:
                lines.append(f"💡 {hint}")
        if res.get("engine_root"):
            lines.append(f"⚙ Moteur : {res['engine_root']}")
        lines.append("🛡 Revue Hermes : " + ("configurée" if res.get("hermes_configured") else "non configurée"))
        if self._last_build is None:
            lines.append("🔨 Build : jamais lancé — utilisez « Compiler ».")
        else:
            lines.append("🔨 Dernier build : " + ("✅ OK" if self._last_build else "❌ échec"))
        return "\n".join(lines)

    def _on_generated(self, res: dict) -> None:
        if not res.get("ok"):
            self.present_result("Génération C++", res)
            return
        self.code_editor.setPlainText(res.get("code", ""))
        self.present_result("Génération C++", res)
        self.friendly_result.setText(
            f"Code généré ({res.get('lines', '?')} lignes, modèle {res.get('model', '?')}).\n"
            "Révisez dans l'éditeur, lancez la revue Hermes, puis validez l'écriture (Trust=0)."
        )

    def _on_reviewed(self, res: dict) -> None:
        if not res.get("ok"):
            self.review_output.setPlainText(f"Revue indisponible : {res.get('error')}")
            self.present_result("Revue Hermes", res)
            return
        review = str(res.get("review") or "").strip()
        self.review_output.setPlainText(review or "Aucun commentaire de revue.")
        self.present_result("Revue Hermes", res)
        self.friendly_result.setText(
            "Revue Hermes terminée — corrigez le code si besoin, puis validez l'écriture (Trust=0)."
        )

    def _on_written(self, res: dict) -> None:
        self.present_result("Écriture source", res)
        if res.get("ok"):
            self.set_status(f"Écrit : {res.get('relative')}", True)

    def _on_built(self, res: dict) -> None:
        self._last_build = bool(res.get("ok") and res.get("success", True))
        if not res.get("ok"):
            self.present_result("Compilation", res)
            return
        ok = bool(res.get("success"))
        head = "✅ Compilation réussie" if ok else "❌ Compilation échouée"
        head += f" — {res.get('target')} {res.get('configuration')} (exit {res.get('exit_code')})"
        tail = str(res.get("stdout_tail") or "") + str(res.get("stderr_tail") or "")
        tail = tail.strip()
        self.present_result("Compilation", res)
        self.friendly_result.setText(head + (f"\n\n{tail[-800:]}" if tail else "\nSortie vide."))
        self.set_status("Compilation", ok)

    def _on_editor_cmd(self, res: dict) -> None:
        self.present_result("Commande éditeur", res)
        if res.get("ok"):
            self.set_status("Commande envoyée à l'éditeur (PIE).", True)
