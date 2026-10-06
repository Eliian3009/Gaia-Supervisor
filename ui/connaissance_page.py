"""ui/connaissance_page.py — Gestion connaissance (+ DeepTutor si dispo)."""
from __future__ import annotations

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QTabWidget,
    QPlainTextEdit,
    QHBoxLayout,
)


def _deeptutor_status() -> str:
    try:
        from ui.deeptutor_page import DeepTutorPage  # noqa: F401
        return (
            "DeepTutor: module UI present — onglet 2. "
            "Si le service local est arrete, l'onglet l'indiquera (pas de faux online)."
        )
    except Exception as e:
        return (
            f"DeepTutor: non disponible ({e.__class__.__name__}). "
            "Utilise Projet → Docs/RAG pour le savoir local."
        )


class ConnaissancePage(QWidget):
    def __init__(self, main_window, deeptutor_widget: QWidget, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self.deeptutor_widget = deeptutor_widget
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        head = QHBoxLayout()
        title = QLabel("Gestion connaissance")
        title.setObjectName("title")
        head.addWidget(title)
        head.addStretch()
        layout.addLayout(head)
        tabs = QTabWidget()
        self.overview = QPlainTextEdit()
        self.overview.setReadOnly(True)
        self._fill_overview()
        tabs.addTab(self.overview, "1 · Vue d'ensemble")
        tabs.addTab(deeptutor_widget, "2 · DeepTutor")
        tabs.addTab(self._build_mit_vault_tab(), "3 · Académie MIT (Vault)")
        layout.addWidget(tabs, 1)
        self.tabs = tabs

    def _build_mit_vault_tab(self) -> QWidget:
        """Onglet Académie MIT — consultation, recherche hybride et quiz."""
        from PyQt6.QtWidgets import (
            QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
            QLineEdit, QTextEdit, QComboBox, QSplitter
        )
        from PyQt6.QtCore import Qt
        from modules.mit_vault import mit_vault

        w = QWidget()
        wl = QVBoxLayout(w)
        wl.setContentsMargins(12, 12, 12, 12)
        wl.setSpacing(10)

        # Header de recherche
        search_row = QHBoxLayout()
        search_lbl = QLabel("🔍 Explorer le MIT :")
        search_lbl.setStyleSheet("color:#c47a3a; font-weight:700;")
        search_row.addWidget(search_lbl)

        self.mit_search_input = QLineEdit()
        self.mit_search_input.setPlaceholderText("Ex: Arbres AVL, Bellman-Ford, SVD, Gradient Descent...")
        search_row.addWidget(self.mit_search_input, 1)

        search_btn = QPushButton("Chercher")
        search_btn.setStyleSheet("background:#2a2218; color:#e0a05a; font-weight:700; padding:6px 14px; border:1px solid #5c4632; border-radius:6px;")
        search_row.addWidget(search_btn)
        wl.addLayout(search_row)

        # Sélecteur de cours direct
        course_row = QHBoxLayout()
        course_row.addWidget(QLabel("Cours phare :"))
        self.mit_course_combo = QComboBox()
        for c in mit_vault.list_courses():
            self.mit_course_combo.addItem(f"[{c['id']}] {c['title']} — {c['dept']}", c['id'])
        course_row.addWidget(self.mit_course_combo, 1)

        quiz_btn = QPushButton("🎯 Générer Quiz MIT")
        quiz_btn.setStyleSheet("background:#1a2e22; color:#34d399; font-weight:700; padding:6px 12px; border:1px solid #059669; border-radius:6px;")
        course_row.addWidget(quiz_btn)
        wl.addLayout(course_row)

        # Zone d'affichage des résultats et preuves
        self.mit_display = QTextEdit()
        self.mit_display.setReadOnly(True)
        self.mit_display.setStyleSheet("background:#120e0b; color:#e8dcc8; font-family:'JetBrains Mono', monospace; font-size:12px; border:1px solid #5c4632; border-radius:8px; padding:10px;")
        wl.addWidget(self.mit_display, 1)

        def _update_course_view():
            cid = self.mit_course_combo.currentData()
            details = mit_vault.get_course_details(cid)
            if details:
                text = (
                    f"═══════════════════════════════════════════════════════════════════\n"
                    f"🏛️ MIT OPENCOURSEWARE — COURS {cid} : {details.get('title')}\n"
                    f"Département : {details.get('dept')}\n"
                    f"Enseignant(s) : {details.get('instructor')}\n"
                    f"═══════════════════════════════════════════════════════════════════\n\n"
                    f"DESCRIPTION DU SYLLABUS :\n{details.get('description')}\n\n"
                    f"THÈMES CLÉS :\n• " + "\n• ".join(details.get('topics', [])) + "\n\n"
                    f"EXTRAIT SCIENTIFIQUE / PREUVE FORMELLE :\n{details.get('sample_excerpt')}\n\n"
                    f"CODE DE RÉFÉRENCE :\n{details.get('code_example')}\n"
                )
                self.mit_display.setPlainText(text)

        def _on_search():
            q = self.mit_search_input.text().strip()
            if not q:
                _update_course_view()
                return
            res = mit_vault.search(q)
            if res:
                out = [f"🔍 RÉSULTATS DE RECHERCHE HYBRIDE POUR « {q} » ({len(res)} trouvés) :\n"]
                for r in res:
                    out.append(
                        f"┌─ [{r['course_id']}] {r['title']} (Pertinence: {r['relevance']}%)\n"
                        f"│  Département : {r['dept']}\n"
                        f"│  Extrait : {r['snippet']}\n"
                        f"│  Preuve formelle : {r['excerpt']}\n"
                        f"└─────────────────────────────────────────────────────────────\n"
                    )
                self.mit_display.setPlainText("\n".join(out))
            else:
                self.mit_display.setPlainText(f"Aucun résultat direct pour « {q} ». Essayez 'AVL', 'Dijkstra', 'SVD' ou 'SGD'.")

        def _on_quiz():
            cid = self.mit_course_combo.currentData()
            questions = mit_vault.generate_quiz(cid)
            out = [f"🎯 EXAMEN BLANC / QUIZ CERTIFIÉ MIT (Cours {cid}) :\n"]
            for i, q in enumerate(questions, 1):
                out.append(
                    f"Question {i} :\n{q['q']}\n" +
                    "\n".join(q['choices']) + "\n\n"
                    f"👉 Réponse correcte : {q['answer']}\n"
                    f"💡 Explication du tribunal JEV : {q['explanation']}\n"
                    f"───────────────────────────────────────────────────────────────\n"
                )
            self.mit_display.setPlainText("\n".join(out))

        self.mit_course_combo.currentIndexChanged.connect(lambda: _update_course_view())
        search_btn.clicked.connect(_on_search)
        self.mit_search_input.returnPressed.connect(_on_search)
        quiz_btn.clicked.connect(_on_quiz)

        _update_course_view()
        return w

    def _fill_overview(self) -> None:
        self.overview.setPlainText(
            "Espace Gestion connaissance\n\n"
            "1. Vue d'ensemble — carte du savoir Ga-iA\n"
            "2. DeepTutor — tutorat / explications\n\n"
            f"{_deeptutor_status()}\n\n"
            "Notes de projet & docs RAG: tuile Projet.\n"
            "Open Notebook (si lance) complete la base documentaire.\n"
            "Trust=0: rien ne sort sans journal Config → Trust."
        )

    def refresh(self):
        self._fill_overview()
        w = self.tabs.currentWidget()
        fn = getattr(w, "refresh", None)
        if callable(fn):
            fn()
