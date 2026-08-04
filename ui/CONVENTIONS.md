# ui/ — Conventions de l'interface (Gaia-Opal)

> **v1.0.0-opal :** le shell actif est **`gaia_opal.py`** + **`apps/*/panel.py`**.  
> Ce dossier fournit thèmes, widgets, `status_column` et panneaux réutilisables (`ui/panels/`).  
> `ui/main_window.py` est **déprécié** — voir `ui/DEPRECATED.md`.

Frontend desktop natif PyQt6, offline, Trust=0.

## Règles (vérifiées ad-hoc à chaque ajout)

### 1. Imports PyQt — séparés par module
```python
from PyQt6.QtWidgets import (QFrame, QVBoxLayout, ...)   # widgets
from PyQt6.QtCore import Qt, QTimer, pyqtSignal          # core (QTimer ICI, jamais dans QtWidgets)
from PyQt6.QtGui import QColor, QPixmap, QPainter       # gui
```
❌ `QTimer` dans `QtWidgets` (ImportError silencieux au runtime).

### 2. Hériter de PanelBase
```python
from ui.panels.base import PanelBase
class XxxPanel(PanelBase):   # jamais (QFrame) direct
```
`PanelBase` expose : `self.t()` (thème), `self.label()`, `self.button()`, `self.title()`.

### 3. Couleurs — via thème, jamais en dur
```python
t = get_t()
title.setStyleSheet(f"color:{t['accent']};")   # ✅
# ❌ "color:#3b82f6;"                            # hardcoded interdit
```

### 4. Chemins / URLs / ports — via config (norme Gaia)
```python
import gaia_common as gc
url = f"http://{gc.cfg('server_host','127.0.0.1')}:{gc.cfg('server_port',8001)}/api/..."
GAIA_BASE = Path(os.environ.get("GAIA_BASE", r"D:\Gaia")).resolve()
```
❌ `"http://127.0.0.1:8001/..."`, `"D:\Gaia\..."` en dur.

### 5. 1 fichier = 1 panneau
`ui/panels/agenda.py` → `AgendaPanel`, `ui/panels/camera.py` → `CameraPanel`, etc.

### 6. Pas d'import circulaire
- `gaia_opal.py` → `import ui.main_window`
- `ui/panels/*` → `from ui.themes import ...` + `from ui.panels.base import PanelBase`
- ❌ `from gaia_opal import get_t` (ancien, cassé)

### 7. Helpers centralisés dans base.py
Répéter le QSS dans chaque panneau = dérive. Utiliser `self.title()`, `self.label()`, `self.button()`.

## Arborescence
```
ui/
├── __init__.py
├── CONVENTIONS.md
├── themes.py            # THEMES (source unique) + get_t/set_theme/apply_theme_opal
├── activity_bar.py       # ActivityBar + ClusterDots
├── sidebar.py            # SidePanel + SidebarList
├── preview.py            # PreviewPane
├── main_window.py        # GaiaOpalWindow (layout ActivityBar|Side|Splitter)
├── widgets/              # widgets réutilisables (optionnel)
│   ├── crt.py            # CRTWidget
│   └── bars.py           # ResourceBar, MicVU
└── panels/
    ├── __init__.py
    ├── base.py           # PanelBase
    ├── dashboard.py      # DashboardPanel (4 CRT + 2 Mic + ressources)
    ├── agenda.py         # AgendaPanel (CALENDRIER mensuel éditable)
    ├── camera.py         # CameraPanel
    ├── voice.py          # VoicePanel
    ├── presence.py       # PresencePanel
    ├── network.py        # NetworkPanel
    ├── terminal.py       # TerminalPanel
    ├── files.py          # FilesPanel
    ├── chat.py           # ChatPanel
    ├── cube.py           # CubePanel (3D)
    ├── github.py         # GitHubPanel
    ├── health.py         # HealthPanel
    └── dreams.py         # DreamsPanel
```

## Preuve (ad-hoc, pas suite green)
À chaque panneau ajouté : instancier dans PyQt6 (QApplication minimal) et
confirmer qu'aucun ImportError / crash au __init__. Script `hermes-verify-*.py`
dans %TEMP%, exécuté puis supprimé.
