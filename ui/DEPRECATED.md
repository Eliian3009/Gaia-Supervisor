# UI legacy — dépréciation v1.2

## Entry point actif

| Fichier | Rôle |
|---------|------|
| **`gaia_opal.py`** | Fenêtre principale — **Ga-iA-Opal-V0.1** (sidebar Accueil/Chat/Réseau/…) |
| **`apps/registry.py`** | Catalogue `AppSpec` + `build_panel()` |
| **`ui/novice_home.py`** | Mode simple (chat Ga-ia) |
| **`ui/expert_sidebar.py`** | Sidebar expert (284 px) — accès rapide, filtre, groupes |
| **`ui/center_stage.py`** | Colonne centrale — fil d'Ariane, pile de panneaux |
| **`ui/status_column.py`** | Colonne état live |

Lancement : `Lancer-GaiaOpal.bat` / `gaia_opal_run.py` → `os.py native` → `gaia_opal.py`.

Shells PyQt retirés : `gaia_opal_premium.py`, `gaia_opal_v2.py` … `v8.py`, `gaia_opal_v9.py`, `gaia_opal_v91.py`, `gaia_opal_v92.py`, `gaia_opal_v93.py` (contenu v9.3 promu dans `gaia_opal.py`).  
`desktop/` (prototype Tauri) n’est **pas** retiré.  
`ui/expert_shell.py` (NavTwoTier) n’est plus le chrome de la fenêtre principale.

## Supprimé (v1.2 — Orange Rouille)

| Ancien module | Remplacement |
|---------------|--------------|
| `ui/sidebar.py` | `ui/expert_sidebar.py` |
| `ui/activity_bar.py` | intégré dans `ExpertSidebar` |
| `ui/preview.py` | `ui/status_column.py` |
| `ui/panels/*` | `apps/*/panel.py` via `apps/registry.py` |
| `ui/widgets/leather.py` | `ui/widgets/wasteland_textures.py` |
| `ui/widgets/crt.py`, `viewer3d.py` | retirés (panels legacy) |
| `ui/main_window.py` | `gaia_opal.py` + `apps/registry.py` |
| Texture `surface_hell` | canvas unique `surface_master` |

Archive complète : `legacy/archived/main_window_full.py`.

## Migration développeur

```python
# Avant (legacy)
from ui.main_window import GaiaOpalWindow

# Après
from gaia_opal import GaiaOpalWindow
from apps.registry import build_panel, list_apps
```
