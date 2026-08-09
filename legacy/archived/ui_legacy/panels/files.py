# -*- coding: utf-8 -*-
"""
ui/panels/files.py — FilesPanel : Explorateur de fichiers arborescence (Gaia-Opal).

- Racine = gc.cfg('base') (PAS de chemin en dur)
- QFileSystemModel + QTreeView : vraie arborescence, tri, filtres
- Double-clic : dossier = expand, fichier = ouvrir (cross-platform)
- Context menu : Ouvrir, Éditer, Supprimer, Copier chemin, Propriétés
- Barre recherche (filtre temps réel sur nom)
- Drag-drop : glisser vers terminal/éditeur (signaux Qt)
- Raccourcis Gaia-Vault : toolbar boutons (Vault, Models, Memory, Docs, Logs, Agenda, Repos, Config)
- Backend : modules.files (API pure, testable)
"""

import os
import subprocess
import platform
from pathlib import Path
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, QTreeView,
    QMenu, QLabel, QToolButton, QStyle
)
from PyQt6.QtCore import Qt, QModelIndex, pyqtSignal, QDir, QUrl
from PyQt6.QtGui import QAction, QDesktopServices, QCursor, QFileSystemModel

from ui.themes import get_t
from ui.panels.base import PanelBase
import gaia_common as gc
import modules.files as mf


class FilesPanel(PanelBase):
    """Explorateur de fichiers complet avec arborescence."""

    # Signaux pour drag-drop vers autres panels
    file_dropped = pyqtSignal(str)      # chemin absolu fichier
    dir_dropped = pyqtSignal(str)       # chemin absolu dossier

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("files")
        self._build_ui()
        self._apply_styles()
        self._load_root()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(6)

        # --- Toolbar principale ---
        bar = QHBoxLayout()

        # Chemin actuel (editable)
        self.path_edit = QLineEdit()
        self.path_edit.setToolTip("Chemin du dossier à explorer (Entrée = ouvrir)")
        self.path_edit.returnPressed.connect(self._on_path_entered)
        bar.addWidget(self.path_edit, 1)

        # Navigation
        self.btn_up = QPushButton("⬆")
        self.btn_up.setToolTip("Dossier parent (Alt+Flèche Haut)")
        self.btn_up.setFixedWidth(36)
        self.btn_up.clicked.connect(self._go_up)
        bar.addWidget(self.btn_up)

        self.btn_refresh = QPushButton("🔄")
        self.btn_refresh.setToolTip("Actualiser (F5)")
        self.btn_refresh.setFixedWidth(36)
        self.btn_refresh.clicked.connect(self._refresh)
        bar.addWidget(self.btn_refresh)

        self.btn_home = QPushButton("🏠")
        self.btn_home.setToolTip("Racine Gaia (Home)")
        self.btn_home.setFixedWidth(36)
        self.btn_home.clicked.connect(self._go_home)
        bar.addWidget(self.btn_home)

        layout.addLayout(bar)

        # --- Raccourcis Gaia-Vault ---
        shortcuts_bar = QHBoxLayout()
        shortcuts_bar.addWidget(QLabel("📎"))
        for sc in mf.gaia_vault_shortcuts():
            btn = QToolButton()
            btn.setText(sc["name"].split(" ", 1)[-1])  # nom sans emoji
            btn.setToolTip(f"Aller à : {sc['path']}")
            btn.setProperty("shortcut_path", sc["path"])
            btn.clicked.connect(lambda checked, p=sc["path"]: self._goto_shortcut(p))
            shortcuts_bar.addWidget(btn)
        shortcuts_bar.addStretch()
        layout.addLayout(shortcuts_bar)

        # --- Barre recherche ---
        search_bar = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("🔍 Rechercher par nom... (Entrée = filtrer)")
        self.search_edit.setToolTip("Filtre en temps réel sur les noms de fichiers/dossiers")
        self.search_edit.textChanged.connect(self._on_search_changed)
        self.search_edit.returnPressed.connect(self._on_search_enter)
        search_bar.addWidget(self.search_edit, 1)
        self.btn_clear_search = QPushButton("✕")
        self.btn_clear_search.setFixedWidth(28)
        self.btn_clear_search.setToolTip("Effacer la recherche (Échap)")
        self.btn_clear_search.clicked.connect(lambda: self.search_edit.clear())
        search_bar.addWidget(self.btn_clear_search)
        layout.addLayout(search_bar)

        # --- Arborescence (QTreeView + QFileSystemModel) ---
        self.model = QFileSystemModel()
        self.model.setReadOnly(False)  # permettre suppression/renommage via UI
        self.model.setFilter(QDir.Filter.AllEntries | QDir.Filter.NoDotAndDotDot | QDir.Filter.Hidden)

        self.tree = QTreeView()
        self.tree.setModel(self.model)
        self.tree.setRootIndex(self.model.index(""))  # sera mis à jour dans _load_root
        self.tree.setAnimated(True)
        self.tree.setIndentation(16)
        self.tree.setSortingEnabled(True)
        self.tree.sortByColumn(0, Qt.SortOrder.AscendingOrder)
        self.tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self._show_context_menu)
        self.tree.doubleClicked.connect(self._on_double_click)
        # Drag-drop
        self.tree.setDragEnabled(True)
        self.tree.setDragDropMode(QTreeView.DragDropMode.DragOnly)
        self.tree.setSelectionMode(QTreeView.SelectionMode.ExtendedSelection)
        layout.addWidget(self.tree, 1)

        # Colonnes : cacher taille/type/date (garder juste nom)
        for col in range(1, self.model.columnCount()):
            self.tree.hideColumn(col)

        # --- Status bar ---
        self.status_lbl = QLabel()
        self.status_lbl.setObjectName("muted")
        layout.addWidget(self.status_lbl)

    def _apply_styles(self):
        t = get_t()
        self.tree.setStyleSheet(f"""
            QTreeView {{
                background:{t['panel2']}; color:{t['ink']};
                border:1px solid {t['line']}; border-radius:6px;
                font-size:12px; font-family:'Consolas','Courier New',monospace;
            }}
            QTreeView::item:hover {{ background:{t['sel']}; }}
            QTreeView::item:selected {{ background:{t['sel']}; color:{t['accent']}; }}
            QHeaderView::section {{
                background:{t['panel']}; color:{t['muted']};
                border:none; border-bottom:1px solid {t['line']};
                padding:4px; font-weight:600; font-size:11px;
            }}
        """)
        self.path_edit.setStyleSheet(f"""
            QLineEdit {{ background:{t['panel2']}; color:{t['ink']};
                border:1px solid {t['line']}; border-radius:4px; padding:4px 8px; }}
        """)
        self.search_edit.setStyleSheet(f"""
            QLineEdit {{ background:{t['panel2']}; color:{t['ink']};
                border:1px solid {t['line']}; border-radius:4px; padding:4px 8px; }}
        """)

    def refresh_theme(self):
        self._apply_styles()

    # --- Racine & navigation ---

    def _load_root(self):
        """Charge la racine Gaia depuis config."""
        root = Path(gc.cfg("base", r"D:\Gaia")).resolve()
        self._set_root(root)

    def _set_root(self, path: Path):
        """Définit la racine du modèle et met à jour l'UI."""
        path = path.resolve()
        self.path_edit.setText(str(path))
        root_index = self.model.setRootPath(str(path))
        self.tree.setRootIndex(root_index)
        self.tree.expand(root_index)
        self._update_status(path)

    def _goto_shortcut(self, rel_path: str):
        """Navigue vers un raccourci Gaia-Vault."""
        target = (Path(gc.cfg("base", r"D:\Gaia")) / rel_path).resolve()
        if target.exists():
            self._set_root(target)

    def _go_home(self):
        self._load_root()

    def _go_up(self):
        current = Path(self.path_edit.text()).parent
        if current != current.parent:  # pas au-delà de la racine disque
            self._set_root(current)

    def _refresh(self):
        """Force le rafraîchissement du modèle."""
        current = Path(self.path_edit.text())
        self.model.setRootPath("")  # reset
        self.model.setRootPath(str(current))
        self.tree.setRootIndex(self.model.index(str(current)))
        self._update_status(current)

    def _on_path_entered(self):
        path = Path(self.path_edit.text())
        if path.exists() and path.is_dir():
            self._set_root(path)
        else:
            self.status_lbl.setText(f"❌ Dossier introuvable : {path}")

    def _update_status(self, path: Path):
        try:
            count = len(list(path.iterdir()))
        except Exception:
            count = 0
        self.status_lbl.setText(f"📂 {path} — {count} éléments")

    # --- Recherche ---

    def _on_search_changed(self, text: str):
        """Filtre temps réel sur le nom (QFileSystemModel supporte setNameFilters)."""
        if text.strip():
            self.model.setNameFilters([f"*{text}*"])
            self.model.setNameFilterDisables(False)  # grise au lieu de cacher
        else:
            self.model.setNameFilters([])

    def _on_search_enter(self):
        """Entrée dans recherche : sélectionne le premier résultat visible."""
        # TODO: implémenter sélection auto du premier match
        pass

    # --- Interactions ---

    def _on_double_click(self, index: QModelIndex):
        path = Path(self.model.filePath(index))
        if path.is_dir():
            # Déjà géré par QTreeView (expand/collapse), mais on peut forcer
            self.tree.setExpanded(index, not self.tree.isExpanded(index))
        else:
            self._open_file(path)

    def _open_file(self, path: Path):
        """Ouvre un fichier avec l'application par défaut (cross-platform)."""
        try:
            system = platform.system().lower()
            if system == "windows":
                os.startfile(str(path))
            elif system == "darwin":
                subprocess.run(["open", str(path)], check=False)
            else:
                subprocess.run(["xdg-open", str(path)], check=False)
            self.status_lbl.setText(f"📄 Ouvert : {path.name}")
            self.file_dropped.emit(str(path))
        except Exception as e:
            self.status_lbl.setText(f"❌ Impossible d'ouvrir : {e}")

    def _show_context_menu(self, pos):
        index = self.tree.indexAt(pos)
        if not index.isValid():
            return

        path = Path(self.model.filePath(index))
        menu = QMenu(self)

        # Actions selon type
        if path.is_dir():
            act_open = menu.addAction("📁 Ouvrir ici")
            act_open.triggered.connect(lambda: self._set_root(path))
        else:
            act_open = menu.addAction("📄 Ouvrir")
            act_open.triggered.connect(lambda: self._open_file(path))
            act_edit = menu.addAction("✏️ Éditer")
            act_edit.triggered.connect(lambda: self._edit_file(path))

        act_copy_path = menu.addAction("📋 Copier chemin")
        act_copy_path.triggered.connect(lambda: self._copy_path(path))

        act_delete = menu.addAction("🗑 Supprimer")
        act_delete.triggered.connect(lambda: self._delete_path(path))

        act_props = menu.addAction("ℹ️ Propriétés")
        act_props.triggered.connect(lambda: self._show_props(path))

        menu.exec(QCursor.pos())

    def _edit_file(self, path: Path):
        """Ouvre le fichier dans l'éditeur par défaut (même que _open_file pour l'instant)."""
        # TODO: intégrer avec un éditeur de code dédié si dispo
        self._open_file(path)

    def _copy_path(self, path: Path):
        from PyQt6.QtWidgets import QApplication
        QApplication.clipboard().setText(str(path))
        self.status_lbl.setText(f"📋 Copié : {path}")

    def _delete_path(self, path: Path):
        """Supprime fichier/dossier (avec confirmation)."""
        from PyQt6.QtWidgets import QMessageBox
        reply = QMessageBox.question(
            self, "Confirmer suppression",
            f"Supprimer définitivement ?\n{path.name}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            if mf.delete(str(path.relative_to(gc.cfg("base", r"D:\Gaia")))):
                self._refresh()
                self.status_lbl.setText(f"🗑 Supprimé : {path.name}")
            else:
                self.status_lbl.setText(f"❌ Échec suppression : {path.name}")

    def _show_props(self, path: Path):
        """Affiche propriétés basiques dans status."""
        try:
            st = path.stat()
            size = f"{st.st_size:,} octets" if path.is_file() else "—"
            mtime = datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            self.status_lbl.setText(f"ℹ️ {path.name} — {size} — Modifié: {mtime}")
        except Exception:
            pass

    # --- Raccourcis clavier ---
    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_F5:
            self._refresh()
        elif event.key() == Qt.Key.Key_Up and event.modifiers() & Qt.KeyboardModifier.AltModifier:
            self._go_up()
        elif event.key() == Qt.Key.Key_Escape:
            self.search_edit.clear()
            self.search_edit.clearFocus()
        else:
            super().keyPressEvent(event)

    # --- Drag-drop data (pour autres panels) ---
    def mimeData(self, indexes):
        """Fournit les chemins pour drag-drop externe."""
        from PyQt6.QtCore import QMimeData, QUrl
        mime = QMimeData()
        urls = []
        for idx in indexes:
            if idx.column() == 0:  # seulement colonne nom
                path = self.model.filePath(idx)
                urls.append(QUrl.fromLocalFile(path))
        if urls:
            mime.setUrls(urls)
        return mime


# Backport datetime for _show_props
from datetime import datetime