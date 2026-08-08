# Architecture — Gaia-OS

## Vue d'ensemble

```
┌─────────────────────────────────────────────────────────────┐
│  Gaia-Opal (gaia_opal.py)                                   │
│  PyQt6 · 21 apps · 3 colonnes · français · Trust=0          │
├─────────────────────────────────────────────────────────────┤
│  apps/registry.py  →  apps/*/panel.py  →  call_tool()       │
├─────────────────────────────────────────────────────────────┤
│  Gaia-OS kernel (kernel/)                                   │
│  boot · ToolRegistry · services · node · audit (Gaialyzer)  │
├─────────────────────────────────────────────────────────────┤
│  core/ + modules/  (~70 modules métier)                     │
│  gaia_common · confirm_tokens · network · email · RAG…      │
└─────────────────────────────────────────────────────────────┘
```

---

## Points d'entrée

| Fichier | Rôle | Usage |
|---------|------|-------|
| **`os.py`** | Boot système Gaia-OS | `native`, `web`, `audit`, `status` |
| **`gaia_opal.py`** | UI bureau | Entry point PyInstaller / dev direct |
| **`supervisor.py`** | API FastAPI + UI web | Opt-in `GAIA_ALLOW_WEB=1` |
| **`gaia_app.py`** | Legacy HUD cube + web | Déprécié v1.1 |
| **`bootstrap.py`** | `sys.path` repo/core/modules | Premier import obligatoire |

---

## Boot kernel

`kernel/boot.py` → `boot_os()` :

1. **INIT** — services, dépendances
2. **MOUNT** — ressources fichiers / IPC
3. **START** — threads, listeners
4. **READY** — ToolRegistry découvert (~268 outils actionnables)

Découverte : `kernel/tool.py` scanne `modules/` et `kernel/`.

Audit sans boot : `python os.py audit`

---

## Couche applications (`apps/`)

| Fichier | Rôle |
|---------|------|
| `registry.py` | 21 `AppSpec` + `build_panel()` |
| `base.py` | `BaseAppPanel`, `call_tool()`, i18n FR |
| `*/panel.py` | UI par application |

Le chat (`gaia_chat.py`) et le cube (`ui_cube.py`) sont des apps spéciales référencées dans le registre.

---

## Couche UI (`ui/`)

| Actif | Rôle |
|-------|------|
| **`status_column.py`** | Colonne droite permanente (v1.0) |
| `themes.py` | Palettes (Claude Sepia, Gaia Crystal, Ga-ia Violet) |
| `panels/*` | Widgets réutilisables (caméra, dashboard, 3D…) |
| `main_window.py` | **Déprécié** — ancien shell 6 panneaux |

---

## Réseau

| Mode | Déclencheur |
|------|-------------|
| **SIM** | Pas de `netsh` Windows, VM, Linux, ou toggle UI |
| **Windows** | `netsh` Wi‑Fi + PowerShell Bluetooth |
| **Forcer** | Confirmation Trust=0 + recovery (`network_force_recovery.py`) |

Persistance : `state/network_backend_pref.json`, `state/network_sim.json`

---

## Cluster (RJ45)

| Nœud | IP par défaut | Rôle |
|------|---------------|------|
| Puissance | `10.0.0.1` | LLM lourds, orchestration |
| Mini-PC | `10.0.0.2` | Tête always-on, caméra |

Config : `gaia.json` → `node_pc_ip`, `node_minipc_ip`  
Code : `kernel/node.py`, ping dans `ui/status_column.py`

---

## Courriel (v1.0)

- Brouillons locaux (toujours)
- SMTP optionnel — `modules/email_client.py`, AES-GCM
- OAuth Microsoft : onglet placeholder v1.1 (`modules/oauth_qr.py`)

---

## Autopilot

- File d'objectifs : `core/autopilot.py`
- Exécution : `modules/agent_loop.py`
- **Seul** le chemin Autopilot peut bypasser Trust=0 (policy autonome)
- Kill-switch : `GAIA_AUTOPILOT=0`

---

## Build

PyInstaller `build_opal.spec` → `dist/Gaia-Opal-<version>/Gaia-Opal-<version>.exe`  
Inno Setup `installer/gaia_opal.iss` → MSI + sources lisibles

Voir [BUILD-AND-INSTALL.md](BUILD-AND-INSTALL.md).
