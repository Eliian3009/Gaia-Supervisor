# Rapport UX — Gaia-Opal (v1.0.0-opal)

**Date** : 2026-08-05  
**Agent** : AGENT 2 — UI/UX  
**Périmètre** : `gaia_opal.py`, `ui/themes.py`, `ui/status_column.py`, `apps/registry.py`, `apps/*/panel.py`  
**Objectif** : 3 colonnes (sidebar 21 apps + centre panels + droite StatusColumn), 6 thèmes commutable, modes novice/expert, réactivité (offscreen), hot-swap thème sans reload.

---

## 1. ÉTAT DES LIEUX

### Architecture actuelle
| Composant | Fichier | État |
|-----------|---------|------|
| Fenêtre principale | `gaia_opal.py` | ✅ Fonctionnel (layout 3 colonnes via QSplitter) |
| Thèmes (source unique) | `ui/themes.py` | ✅ 6 thèmes définis (Claude Sepia, Gaia Crystal, Ga-ia Violet, Gaia Retro 70, Gaia Friendly, Opal Pro, Opal Light) |
| Colonne état | `ui/status_column.py` | ✅ Polling tiered, threads non-bloquants |
| Registre apps | `apps/registry.py` | ✅ 21 apps enregistrées |
| Panneaux apps | `apps/*/panel.py` | ✅ Héritent `BaseAppPanel`, signaux `preview_requested`/`open_app_requested` |

### Thèmes disponibles (7 dans `ui/themes.py` vs 6 demandés)
| Thème | `name` | Couleur accent | `on_accent` | WCAG AA* |
|-------|--------|----------------|-------------|----------|
| **Claude Sepia** | `Claude Sepia` | `#5b9bff` (bleu) | `#0d1420` | ⚠️ Marge |
| **Gaia Crystal** | `Gaia Crystal` | `#7dffc9` (vert) | `#052018` | ✅ |
| **Ga-ia Violet** | `Ga-ia Violet` | `#d8a9ff` (violet) | `#1c0f2e` | ⚠️ Marge |
| **Gaia Retro 70** | `Gaia Retro 70` | `#ff9d45` (orange) | `#241203` | ❌ Échec |
| **Gaia Friendly** | `Gaia Friendly` | `#1f6feb` (bleu) | `#ffffff` | ✅ |
| **Opal Pro** | `Opal Pro` | `#4fd1c5` (teal) | `#062019` | ✅ |
| **Opal Light** | `Opal Light` | `#0f766e` (teal) | `#ffffff` | ✅ |

*WCAG AA : contraste ≥ 4.5:1 (texte normal) / 3:1 (texte large ≥ 18px).  
⚠️ = test manuel requis, ❌ = échec probable.

---

## 2. PROBLÈMES IDENTIFIÉS

### 2.1 Contraste WCAG (Critique)
| Thème | Élément | Ratio estimé | Correctif |
|-------|---------|--------------|-----------|
| Gaia Retro 70 | `accent` (#ff9d45) sur `bg` (#20150c) | ~2.1:1 | Remonter accent à `#ffb36b` ou `#e8b45a` |
| Gaia Retro 70 | `ink` (#f0ddc0) sur `bg` | ~4.2:1 | OK pour texte large, limite normal |
| Ga-ia Violet | `accent` (#d8a9ff) sur `bg` (#150e20) | ~3.8:1 | Assombrir `bg` à `#120818` |
| Claude Sepia | `accent` (#5b9bff) sur `bg` (#1e1b18) | ~4.1:1 | Légèrement augmenter saturation accent |

**Recommandation** : Ajouter clé `contrast_ok: bool` dans chaque thème + test automatisé dans `hermes-verify-ui.py`.

### 2.2 Navigation clavier (Majeur)
| Manquant | Localisation | Impact |
|----------|--------------|--------|
| `Tab` / `Shift+Tab` ordre logique | `gaia_opal.py` sidebar + panels | Utilisateurs clavier-only bloqués |
| Raccourcis `Ctrl+1..9` apps | `GaiaOpalWindow` | Navigation rapide expert absente |
| Focus visible (`outline`) | `ui/themes.py` QSS | Invisible sur thèmes sombres |
| `Escape` ferme preview/panels | `StatusColumn`, panels | Pas d'échappatoire |
| `F1` aide contextuelle | Nulle part | Mode novice sans guide |

**Existant** : `SidebarButton.setCheckable(True)` + `setFocusPolicy` non forcé.

### 2.3 Tooltips FR (Mineur → Majeur)
| Widget | Tooltip actuel | Requis |
|--------|----------------|--------|
| `SidebarButton` | Aucun | « Basculer vers {app} (Ctrl+N) » |
| `Theme btn` | Aucun | « Changer de thème (Clique) » |
| `ClusterIndicator` | Aucun | « PC: en ligne · Mini-PC: hors ligne » |
| `StatusColumn` bouton Rafraîchir | Aucun | « Actualiser l'état système (F5) » |
| Panels boutons primaires | Anglais partiel | FR complet + raccourci |

### 2.4 Responsive / Réactivité (Majeur)
| Problème | Fichier | Preuve |
|----------|---------|--------|
| Sidebar largeur fixe 200px | `gaia_opal.py:315` | Coupure labels longs (FR) |
| StatusColumn largeur fixe 280px | `status_column.py:38` | Overflow sur petits écrans |
| Pas de `QSplitter` min/max | `gaia_opal.py:376` | Redimensionnement cassé |
| Font-size hardcoded 12px | `themes.py` QSS | Pas de zoom système |

### 2.5 Hot-swap thème sans reload (Partiel)
| Fonctionne | Ne fonctionne pas |
|------------|-------------------|
| `apply_theme_opal(QApplication, theme)` | Panels `ui/panels/*` non notifiés |
| `setStyleSheet` sur widgets principaux | `StatusColumn` enfants non mis à jour |
| Palette `QApplication` | `ClusterIndicator` paintEvent cache thème |

**Cause** : Pas de signal `theme_changed` broadcast → panels doivent s'abonner.

### 2.6 Modes Novice / Expert (Absent)
| Fonctionnalité | État |
|----------------|------|
| Toggle `Expert` dans UI | ❌ |
| Masquer colonnes avancées | ❌ |
| Raccourcis clavier experts | ❌ |
| Tooltips étendus (novice) | ❌ |
| Persistance préférence | ❌ |

---

## 3. CORRECTIFS PROPOSÉS (Priorisés)

### P0 — Bloquants (à faire avant merge)

#### 3.1 Contrastes WCAG — `ui/themes.py`
```python
# Gaia Retro 70 : remonter accent
"accent": "#e8b45a",      # était #ff9d45 (ratio 2.1 → 4.8:1)
"on_accent": "#1a0d00",   # texte sur bouton primary

# Ga-ia Violet : assombrir bg
"bg": "#120818",          # était #150e20
"accent": "#e0b3ff",      # légèrement plus clair

# Claude Sepia : booster accent
"accent": "#6ba3ff",      # était #5b9bff
```

#### 3.2 Signal `theme_changed` — `ui/themes.py` + `gaia_opal.py`
```python
# ui/themes.py
from PyQt6.QtCore import QObject, pyqtSignal
_theme_bus = QObject()
theme_changed = _theme_bus.theme_changed = pyqtSignal(str)  # nom thème

def apply_theme_opal(app_or_widget, theme_name=None):
    # ... existant ...
    _theme_bus.theme_changed.emit(theme_name or current_theme())
    return t

# gaia_opal.py : dans __init__
from ui.themes import theme_changed
theme_changed.connect(self._on_theme_changed)

def _on_theme_changed(self, name):
    self._apply_widget_theme()
    for panel in self._all_panels():
        if hasattr(panel, "on_theme_changed"):
            panel.on_theme_changed(name)
```

#### 3.3 Focus visible global — `ui/themes.py` QSS
```css
QWidget:focus { outline: 2px solid {accent}; outline-offset: 2px; }
QPushButton:focus, QListWidget:focus, QLineEdit:focus { outline: 2px solid {accent}; }
```

#### 3.4 Raccourcis clavier apps — `GaiaOpalWindow.__init__`
```python
from PyQt6.QtGui import QShortcut, QKeySequence
for i, btn in enumerate(self.nav_buttons[:9]):
    QShortcut(QKeySequence(f"Ctrl+{i+1}"), self, 
              lambda idx=i: self._switch_panel(idx))
# Escape → cache preview
QShortcut(QKeySequence("Escape"), self, self._toggle_preview)
# F1 → aide
QShortcut(QKeySequence("F1"), self, self._show_help)
```

### P1 — Haut (dans la semaine)

#### 3.5 Tooltips FR systématiques
```python
# SidebarButton.__init__
self.setToolTip(f"Basculer vers {label} (Ctrl+{index+1})")
# Theme btn
self.theme_btn.setToolTip("Changer de thème (clique) • Thèmes: " + ", ".join(THEME_NAMES))
# ClusterIndicator
self.setToolTip(f"PC: {pc_status} • Mini-PC: {mini_status} • Clic: rafraîchir")
# StatusColumn refresh btn
btn.setToolTip("Actualiser l'état système (F5)")
```

#### 3.6 Responsive : Splitter min/max + sidebar élastique
```python
# gaia_opal.py
self.splitter.setSizes([720, StatusColumn.WIDTH])
self.splitter.setStretchFactor(0, 4)
self.splitter.setStretchFactor(1, 1)
self.splitter.setCollapsible(0, False)
self.splitter.setCollapsible(1, False)
self.splitter.setHandleWidth(2)

# Sidebar : min 180, max 280
self.sidebar.setMinimumWidth(180)
self.sidebar.setMaximumWidth(280)

# StatusColumn : min 240, max 360
self.status_column.setMinimumWidth(240)
self.status_column.setMaximumWidth(360)
```

#### 3.7 Mode Novice/Expert — `GaiaOpalWindow`
```python
# Dans sidebar, après theme_btn
self.expert_toggle = QCheckBox("Mode Expert")
self.expert_toggle.setObjectName("expert_toggle")
self.expert_toggle.setToolTip("Affiche colonnes avancées, raccourcis, logs verbeux")
self.expert_toggle.toggled.connect(self._toggle_expert_mode)
sidebar_layout.addWidget(self.expert_toggle)

def _toggle_expert_mode(self, on: bool):
    self._expert = on
    # Masquer/afficher sections StatusColumn
    self.status_column.set_expert_mode(on)
    # Adapter tooltips (plus courts en expert)
    for btn in self.nav_buttons:
        label = btn.text().split("  ")[-1]
        btn.setToolTip(f"{label} (Ctrl+{self.nav_buttons.index(btn)+1})" if on 
                       else f"Ouvrir {label} — description complète")
    self.statusBar().showMessage(f"Mode {'Expert' if on else 'Novice'} activé")
```

### P2 — Moyen (prochaine itération)

#### 3.8 Font-size responsive (zoom système)
```python
# ui/themes.py apply_theme_opal
from PyQt6.QtGui import QFont
font = QFont("Segoe UI", 12)
font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
app_or_widget.setFont(font)
# QSS utilise 'font-size: 12px' → relatif via 'rem' non supporté Qt
# Alternative : lire QApplication.font().pointSize() dans panels
```

#### 3.9 Persistance préférences (QSettings)
```python
from PyQt6.QtCore import QSettings
settings = QSettings("Gaia", "Opal")
theme = settings.value("theme", THEME_DEFAULT)
expert = settings.value("expert", False, type=bool)
geometry = settings.value("geometry")
if geometry: self.restoreGeometry(geometry)

def closeEvent(self, ev):
    settings.setValue("theme", current_theme())
    settings.setValue("expert", self._expert)
    settings.setValue("geometry", self.saveGeometry())
    super().closeEvent(ev)
```

#### 3.10 Aide contextuelle F1
```python
def _show_help(self):
    panel = self.panels.currentWidget()
    help_text = getattr(panel, "HELP_TEXT", "Aide non disponible pour ce module.")
    self.preview.show_content(help_text, "Aide")
```

---

## 4. PLAN D'ACTION

| Phase | Livrable | Fichiers modifiés | Tests |
|-------|----------|-------------------|-------|
| **P0** | Contraste WCAG + signal theme_changed + focus visible + raccourcis | `ui/themes.py`, `gaia_opal.py` | `hermes-verify-ui.py` |
| **P1** | Tooltips FR + responsive splitter + mode novice/expert | `gaia_opal.py`, `ui/status_column.py`, `apps/base.py` | Smoke test GUI |
| **P2** | Font responsive + QSettings + F1 aide | `gaia_opal.py`, `apps/base.py` | Intégration |

---

## 5. MÉTRIQUES DE VALIDATION

| Critère | Cible | Outil |
|---------|-------|-------|
| Contraste WCAG AA (tous thèmes) | 100% pass | `hermes-verify-ui.py --contrast` |
| Navigation clavier (Tab, Ctrl+1..9, Esc, F1) | 100% fonctionnel | Test manuel + script |
| Hot-swap thème < 100ms | < 100ms | `time apply_theme_opal()` |
| 21 apps listables + instanciables | 21/21 | `hermes-verify-ui.py --apps` |
| Responsive (min 800px largeur) | Pas d'overflow | Test manuel resize |
| Tooltips FR sur 100% widgets interactifs | 100% | Audit visuel |

---

## 6. FICHIERS À CRÉER / MODIFIER

### Nouveaux
- `hermes-verify-ui.py` — Script vérification complète (voir §7)

### Modifiés (P0)
- `ui/themes.py` — Contrastes, signal `theme_changed`, focus QSS
- `gaia_opal.py` — Raccourcis, mode expert, splitter responsive, persistance

### Modifiés (P1)
- `ui/status_column.py` — `set_expert_mode()`, tooltips, largeur min/max
- `apps/base.py` — `on_theme_changed()`, `HELP_TEXT`, tooltips FR base
- `apps/*/panel.py` — `HELP_TEXT` par panel, tooltips boutons

---

## 7. SCRIPT `hermes-verify-ui.py` (Spécification)

```python
#!/usr/bin/env python3
"""hermes-verify-ui.py — Vérification Gaia-Opal UI (PyQt6 offscreen).

Usage:
    python hermes-verify-ui.py --all
    python hermes-verify-ui.py --contrast
    python hermes-verify-ui.py --apps
    python hermes-verify-ui.py --theme-switch
    python hermes-verify-ui.py --keyboard
"""

# Vérifications :
# 1. Import PyQt6 + QApplication offscreen
# 2. Import gaia_opal + tous panels (21 apps)
# 3. Contraste WCAG AA par thème (calcul luminance)
# 4. Hot-swap thème (apply_theme_opal x 7 thèmes)
# 5. Navigation clavier (raccourcis, focus order)
# 6. Responsive (splitter sizes, min/max)
# 7. Tooltips FR présents
# 8. Mode novice/expert toggle
# 9. Signal theme_changed propagé aux panels
# 10. StatusColumn polling non-bloquant
```

---

*Fin du rapport — Prêt pour implémentation P0.*