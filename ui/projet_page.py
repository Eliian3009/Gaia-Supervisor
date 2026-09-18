"""ui/projet_page.py — Onglet Projet : projets/dossiers + RAG existant."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QListWidget,
    QListWidgetItem, QTabWidget, QInputDialog, QMessageBox, QPlainTextEdit,
    QSplitter, QAbstractItemView,
)

try:
    from modules import projects_store as ps
except Exception:  # pragma: no cover
    ps = None  # type: ignore


class ProjetPage(QWidget):
    """Conteneur Projet : gestion projets + panneau RAG (ex-Documents)."""

    def __init__(self, main_window, rag_widget: QWidget, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self.rag_widget = rag_widget
        self._build_ui()
        self.refresh_projects()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        title = QLabel("📁 Projet")
        title.setObjectName("title")
        layout.addWidget(title)

        tabs = QTabWidget()
        tabs.addTab(self._projects_tab(), "🗂️ Projets")
        tabs.addTab(self.rag_widget, "📚 Docs / RAG")
        layout.addWidget(tabs, 1)
        self.tabs = tabs

    def _projects_tab(self) -> QWidget:
        page = QWidget()
        root = QHBoxLayout(page)
        split = QSplitter(Qt.Orientation.Horizontal)

        left = QWidget()
        ll = QVBoxLayout(left)
        ll.setContentsMargins(0, 0, 8, 0)
        ll.addWidget(QLabel("Projets"))
        self.project_list = QListWidget()
        self.project_list.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.project_list.model().rowsMoved.connect(lambda *a: self._persist_project_order())
        self.project_list.currentItemChanged.connect(self._on_project_selected)
        ll.addWidget(self.project_list, 1)
        row = QHBoxLayout()
        b_new = QPushButton("＋ Projet")
        b_new.clicked.connect(self._new_project)
        b_up = QPushButton("↑")
        b_up.clicked.connect(lambda: self._move_project(-1))
        b_dn = QPushButton("↓")
        b_dn.clicked.connect(lambda: self._move_project(1))
        row.addWidget(b_new)
        row.addWidget(b_up)
        row.addWidget(b_dn)
        ll.addLayout(row)
        split.addWidget(left)

        right = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(8, 0, 0, 0)
        self.proj_title = QLabel("Sélectionne un projet")
        self.proj_title.setStyleSheet("font-size:16px; font-weight:600;")
        rl.addWidget(self.proj_title)
        rl.addWidget(QLabel("Dossiers"))
        self.folder_list = QListWidget()
        self.folder_list.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.folder_list.model().rowsMoved.connect(lambda *a: self._persist_folder_order())
        rl.addWidget(self.folder_list, 1)
        frow = QHBoxLayout()
        bf = QPushButton("＋ Dossier")
        bf.clicked.connect(self._new_folder)
        frow.addWidget(bf)
        rl.addLayout(frow)
        rl.addWidget(QLabel("Créations & notes Ga-iA"))
        self.items_view = QPlainTextEdit()
        self.items_view.setReadOnly(True)
        rl.addWidget(self.items_view, 1)
        bn = QPushButton("Note Ga-iA…")
        bn.clicked.connect(self._add_gaia_note)
        rl.addWidget(bn)
        split.addWidget(right)
        split.setSizes([280, 520])
        root.addWidget(split)
        return page

    def refresh_projects(self) -> None:
        self.project_list.clear()
        if not ps:
            self.project_list.addItem("(projects_store indisponible)")
            return
        for p in ps.list_projects():
            item = QListWidgetItem(p.get("name") or p.get("slug") or p["id"])
            item.setData(Qt.ItemDataRole.UserRole, p["id"])
            self.project_list.addItem(item)

    def current_project_id(self) -> str | None:
        it = self.project_list.currentItem()
        return it.data(Qt.ItemDataRole.UserRole) if it else None


    def _on_project_selected(self, cur, _prev=None) -> None:
        if not cur:
            return
        pid = cur.data(Qt.ItemDataRole.UserRole) if hasattr(cur, 'data') else None
        if pid is None:
            pid = self.current_project_id()
        if not pid:
            return
        try:
            from modules import projects_store as ps
            ps.set_current_project(str(pid))
            proj = ps.get_project(str(pid))
        except Exception as e:
            if hasattr(self, 'items_view'):
                self.items_view.setPlainText('Erreur projet: %s' % e)
            return
        name = (proj or {}).get('name') or str(pid)
        if hasattr(self, 'proj_title'):
            self.proj_title.setText(name)
        mw = getattr(self, 'main_window', None)
        if mw is not None and hasattr(mw, 'on_current_project_changed'):
            try:
                mw.on_current_project_changed(str(pid), name)
            except Exception:
                pass
        if hasattr(self, 'folder_list'):
            self.folder_list.clear()
            for f in ps.list_folders(str(pid)):
                it = QListWidgetItem(f.get('name') or f['id'])
                it.setData(Qt.ItemDataRole.UserRole, f['id'])
                self.folder_list.addItem(it)
        lines = ['Projet courant: %s' % name, '']
        try:
            for a in ps.list_artifacts(str(pid)):
                kind = a.get('kind')
                title = a.get('title') or a.get('ref')
                when = a.get('created_at') or a.get('ts') or ''
                lines.append('- [%s] %s (%s)' % (kind, title, when))
        except Exception:
            pass
        for c in ps.list_creations(str(pid)):
            lines.append('- creation [%s] %s (%s)' % (c.get('kind'), c.get('title'), c.get('created_at', '')))
        for n in ps.list_notes(str(pid))[:30]:
            lines.append('- note %s' % getattr(n, 'name', n))
        view = getattr(self, 'items_view', None) or getattr(self, 'items_area', None)
        if view is not None:
            view.setPlainText('\n'.join(lines) if len(lines) > 2 else '(vide — Chat/Creation alimentent ce projet)')


    def _new_project(self) -> None:
        if not ps:
            return
        name, ok = QInputDialog.getText(self, "Nouveau projet", "Nom du projet :")
        if not ok or not name.strip():
            return
        ps.create_project(name.strip())
        self.refresh_projects()

    def _new_folder(self) -> None:
        pid = self.current_project_id()
        if not pid or not ps:
            QMessageBox.information(self, "Projet", "Choisis un projet d'abord.")
            return
        name, ok = QInputDialog.getText(self, "Nouveau dossier", "Nom du dossier :")
        if not ok or not name.strip():
            return
        ps.create_folder(pid, name.strip())
        self._on_project_selected(self.project_list.currentItem())

    def _move_project(self, delta: int) -> None:
        row = self.project_list.currentRow()
        if row < 0:
            return
        new = row + delta
        if new < 0 or new >= self.project_list.count():
            return
        item = self.project_list.takeItem(row)
        self.project_list.insertItem(new, item)
        self.project_list.setCurrentRow(new)
        self._persist_project_order()

    def _persist_project_order(self) -> None:
        if not ps:
            return
        ids = []
        for i in range(self.project_list.count()):
            ids.append(self.project_list.item(i).data(Qt.ItemDataRole.UserRole))
        ps.reorder_projects([i for i in ids if i])

    def _persist_folder_order(self) -> None:
        pid = self.current_project_id()
        if not pid or not ps:
            return
        ids = []
        for i in range(self.folder_list.count()):
            ids.append(self.folder_list.item(i).data(Qt.ItemDataRole.UserRole))
        ps.reorder_folders(pid, [i for i in ids if i])

    def _add_gaia_note(self) -> None:
        pid = self.current_project_id()
        if not pid or not ps:
            return
        title, ok = QInputDialog.getText(self, "Note Ga-iA", "Titre :")
        if not ok:
            return
        body, ok2 = QInputDialog.getMultiLineText(self, "Note Ga-iA", "Contenu :")
        if not ok2:
            return
        ps.add_note(pid, title or "Note", body or "", author="gaia")
        self._on_project_selected(self.project_list.currentItem())
