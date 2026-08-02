"""ui/panels/agenda.py — AgendaPanel : CALENDRIER MENSUEL éditable (M4).

Chaque case = une journée. Double-clic sur une case -> éditeur d'événements
(ajout / modification / suppression directe). Navigation mois préc/suiv.
Persistance locale dans <GAIA_BASE>/agenda/calendar.json (isolé de daily_agent,
rétro-compatible). Norme Gaia : aucun chemin en dur (GAIA_BASE env-overridable).
Couleurs des catégories : dans le thème (clé 'cat') — aucun hex hardcodé.
"""
import os
import json
import threading
from datetime import datetime, date, timedelta
from pathlib import Path

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton,
    QDialog, QLineEdit, QTextEdit, QComboBox, QCheckBox, QListWidget,
    QListWidgetItem, QFrame, QSizePolicy, QApplication
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor

from ui.themes import get_t
from ui.panels.base import PanelBase

GAIA_BASE = Path(os.environ.get("GAIA_BASE", r"D:\Gaia")).resolve()
AGENDA_DIR = GAIA_BASE / "agenda"
CALENDAR_FILE = AGENDA_DIR / "calendar.json"

WEEKDAYS = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]


def _cat_color(cat, t=None):
    """Couleur d'une catégorie d'événement, depuis le thème courant."""
    t = t or get_t()
    return t.get("cat", {}).get(cat, t.get("muted"))


class DayCell(QFrame):
    """Une case = un jour du calendrier. Affiche date + événements."""
    def __init__(self, day: date, items, on_open):
        super().__init__()
        self.day = day
        self.items = items
        self.on_open = on_open
        self.setObjectName("daycell")
        self.setMinimumSize(110, 90)
        self.setToolTip(f"{day.strftime('%A %d %B %Y')} — double-clic pour éditer")
        self._build()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(2)
        t = get_t()
        # En-tête date
        head = QLabel(str(self.day.day))
        is_today = self.day == date.today()
        head.setStyleSheet(
            f"font-size:13px; font-weight:700; color:"
            f"{t['accent'] if is_today else t['ink']};"
            f"background:{t['sel'] if is_today else 'transparent'};"
            f"border-radius:4px; padding:1px 4px;"
        )
        lay.addWidget(head)
        # Événements
        for it in self.items[:3]:
            dot = QLabel(f"• {it.get('heure', '')} {it.get('texte', '')}"[:24])
            cat = it.get("categorie", "perso")
            color = _cat_color(cat, t)
            dot.setStyleSheet(f"font-size:10px; color:{color};")
            dot.setToolTip(it.get("texte", ""))
            lay.addWidget(dot)
        if len(self.items) > 3:
            more = QLabel(f"+{len(self.items) - 3}…")
            more.setStyleSheet(f"font-size:10px; color:{t['dim']};")
            lay.addWidget(more)
        lay.addStretch()
        self.setStyleSheet(
            f"QFrame#daycell {{ background:{t['panel2']}; border:1px solid {t['line']};"
            f"border-radius:6px; }} QFrame#daycell:hover {{ border:1px solid {t['accent']}; }}"
        )

    def mouseDoubleClickEvent(self, ev):
        self.on_open(self.day)


class EventDialog(QDialog):
    """Éditeur d'événements pour un jour donné."""
    def __init__(self, day: date, items, parent=None):
        super().__init__(parent)
        self.day = day
        self.items = list(items)
        self.setWindowTitle(f"📋 {day.strftime('%A %d %B %Y')}")
        self.setMinimumSize(380, 440)
        self._build()

    def _build(self):
        lay = QVBoxLayout(self)
        # Liste existante
        self.list = QListWidget()
        self.list.setToolTip("Sélectionnez un événement puis 🗑 Supprimer")
        self._refresh_list()
        lay.addWidget(self.list, 1)

        # Formulaire ajout
        frm = QVBoxLayout()
        self.inp_texte = QLineEdit()
        self.inp_texte.setPlaceholderText("Texte de l'événement…")
        self.inp_heure = QLineEdit()
        self.inp_heure.setPlaceholderText("Heure (HH:MM, optionnel)")
        self.inp_cat = QComboBox()
        self.inp_cat.addItems(["travail", "perso", "urgent"])
        self.inp_prio = QComboBox()
        self.inp_prio.addItems(["1", "2", "3"])
        self.inp_prio.setCurrentText("2")
        self.inp_rappel = QCheckBox("Rappel")
        row = QHBoxLayout()
        row.addWidget(QLabel("Cat :"))
        row.addWidget(self.inp_cat)
        row.addWidget(QLabel("Prio :"))
        row.addWidget(self.inp_prio)
        row.addWidget(self.inp_rappel)
        frm.addWidget(self.inp_texte)
        frm.addWidget(self.inp_heure)
        frm.addLayout(row)
        lay.addLayout(frm)

        # Boutons
        btns = QHBoxLayout()
        self.btn_add = QPushButton("➕ Ajouter")
        self.btn_del = QPushButton("🗑 Supprimer")
        self.btn_close = QPushButton("✓ Fermer")
        self.btn_add.setObjectName("primary")
        self.btn_add.setToolTip("Ajoute l'événement (Entrée = raccourci)")
        self.btn_del.setToolTip("Supprime l'événement sélectionné")
        btns.addWidget(self.btn_add)
        btns.addWidget(self.btn_del)
        btns.addWidget(self.btn_close)
        lay.addLayout(btns)

        self.btn_add.clicked.connect(self._add)
        self.btn_del.clicked.connect(self._delete)
        self.btn_close.clicked.connect(self.accept)
        self.inp_texte.returnPressed.connect(self._add)

    def _refresh_list(self):
        self.list.clear()
        t = get_t()
        for i, it in enumerate(self.items):
            txt = f"{it.get('heure', '  ') or '  '} {it.get('texte', '')}"
            item = QListWidgetItem(txt)
            item.setData(Qt.ItemDataRole.UserRole, i)
            item.setForeground(QColor(_cat_color(it.get("categorie", "perso"), t)))
            self.list.addItem(item)

    def _add(self):
        texte = self.inp_texte.text().strip()
        if not texte:
            return
        self.items.append({
            "texte": texte,
            "heure": self.inp_heure.text().strip() or None,
            "categorie": self.inp_cat.currentText(),
            "priorite": int(self.inp_prio.currentText()),
            "rappel": self.inp_rappel.isChecked(),
            "fait": False,
            "cree": datetime.now().isoformat(timespec="seconds"),
        })
        self.inp_texte.clear()
        self.inp_heure.clear()
        self._refresh_list()

    def _delete(self):
        row = self.list.currentRow()
        if row >= 0:
            del self.items[row]
            self._refresh_list()


class AgendaPanel(PanelBase):
    """Calendrier mensuel : grille de cases (1/jour), éditable au double-clic."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("agenda")
        self._year = date.today().year
        self._month = date.today().month
        self._data = self._load()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        # Titre + navigation
        top = QHBoxLayout()
        self.title = QLabel()
        self.btn_prev = QPushButton("◀")
        self.btn_prev.setObjectName("primary")
        self.btn_prev.setToolTip("Mois précédent")
        self.btn_next = QPushButton("▶")
        self.btn_next.setObjectName("primary")
        self.btn_next.setToolTip("Mois suivant")
        self.btn_today = QPushButton("Aujourd'hui")
        self.btn_today.setObjectName("primary")
        self.btn_today.setToolTip("Revenir au mois courant")
        top.addWidget(self.btn_prev)
        top.addWidget(self.title)
        top.addWidget(self.btn_next)
        top.addStretch()
        top.addWidget(self.btn_today)
        layout.addLayout(top)

        # Jours de la semaine
        wd = QHBoxLayout()
        self._wd_labels = []
        for d in WEEKDAYS:
            lbl = QLabel(d)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._wd_labels.append(lbl)
            wd.addWidget(lbl)
        layout.addLayout(wd)

        # Grille calendrier
        self.grid = QGridLayout()
        self.grid.setSpacing(4)
        layout.addLayout(self.grid, 1)

        self.btn_prev.clicked.connect(lambda: self._nav(-1))
        self.btn_next.clicked.connect(lambda: self._nav(1))
        self.btn_today.clicked.connect(self._goto_today)

        self._apply_styles()
        self._render()

    def _apply_styles(self):
        t = get_t()
        self.title.setStyleSheet(f"font-size:15px; font-weight:600; color:{t['accent']};")
        for lbl in self._wd_labels:
            lbl.setStyleSheet(f"font-size:11px; color:{t['muted']}; font-weight:600;")

    def refresh_theme(self):
        self._apply_styles()
        self._render()

    # --- persistance ---
    def _load(self):
        try:
            if CALENDAR_FILE.exists():
                return json.loads(CALENDAR_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
        return {}

    def _save(self):
        try:
            AGENDA_DIR.mkdir(parents=True, exist_ok=True)
            CALENDAR_FILE.write_text(json.dumps(self._data, ensure_ascii=False, indent=2),
                                      encoding="utf-8")
        except Exception:
            pass

    def _items_for(self, day: date):
        return self._data.get(day.isoformat(), [])

    # --- navigation ---
    def _nav(self, delta):
        m = self._month + delta
        y = self._year
        if m < 1:
            m = 12; y -= 1
        elif m > 12:
            m = 1; y += 1
        self._year, self._month = y, m
        self._render()

    def _goto_today(self):
        self._year = date.today().year
        self._month = date.today().month
        self._render()

    # --- rendu ---
    def _render(self):
        t = get_t()
        self.title.setText(date(self._year, self._month, 1).strftime("%B %Y").capitalize())
        # clear grid
        while self.grid.count():
            w = self.grid.takeAt(0).widget()
            if w:
                w.deleteLater()
        # 1re semaine : quel lundi ?
        first = date(self._year, self._month, 1)
        # Monday=0 .. Sunday=6
        offset = (first.weekday())  # 0=Lun
        start = first - timedelta(days=offset)
        for i in range(42):  # 6 semaines * 7
            day = start + timedelta(days=i)
            r, c = divmod(i, 7)
            items = self._items_for(day)
            cell = DayCell(day, items, self._open_day)
            self.grid.addWidget(cell, r, c)

    def _open_day(self, day: date):
        items = self._items_for(day)
        dlg = EventDialog(day, items, self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            # Sauvegarde (meme si vide -> retire le jour)
            if dlg.items:
                self._data[day.isoformat()] = dlg.items
            else:
                self._data.pop(day.isoformat(), None)
            self._save()
            self._render()
