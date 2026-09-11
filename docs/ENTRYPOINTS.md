# Entrypoints Gaia-OS / Ga-iA-Opal-V0.1

Même dépôt, **deux OS** : Windows (PC-Puissance) et Linux / Omarchy (Mini-PC, tablette).

## Boot unique (UI PyQt6)

```text
Windows : Lancer-GaiaOpal*.bat
            → scripts/launchers/_boot.bat  (python.exe du .venv)
Linux   : scripts/launch-gaia-opal.sh
            → .venv/bin/python si présent
commun  : gaia_opal_run.py     (crash_guard, re-exec venv, logs, HiDPI, splash)
            → core/opal_boot.py
            → os.py native     (kernel.boot_os, GAIA_LAUNCHER_OWNS_UI=1 → pas d’UI)
            → gaia_opal.py     (Ga-iA-Opal-V0.1 GaiaOpalWindow, stderr → logs/gaia-ui-stderr.log)

python os.py native            # seul : kernel + UI (stderr loggé, pas DEVNULL)
```

UI canonique : **Ga-iA-Opal-V0.1 — Console IA locale** (`gaia_opal.py` uniquement).  
Sidebar : logo `assets/ga-ia-logo.png` + Accueil / Chat / Réseau / Création / Vision / DeepTutor / Reconnaissance / Providers / Voix / Configuration.  
Lanceurs : `gaia_opal_run.py` / `core/opal_boot.py` → `gaia_opal.py` uniquement.  
Shells PyQt retirés : `gaia_opal_premium.py`, `gaia_opal_v2.py` … `gaia_opal_v9.py`, `gaia_opal_v91.py`, `gaia_opal_v92.py`, `gaia_opal_v93.py`.  
`desktop/` (Tauri) n’est **pas** retiré.

Toute la chaîne utilise **le même** `sys.executable` (venv). Jamais le Python du PATH / `C:\Program Files\Python311`.

### Windows (PC-Puissance) — **non exécutés** dans l’audit cloud Linux

| Lanceur | Effet |
|---------|--------|
| `Lancer-GaiaOpal.bat` | Boot unique (défaut) |
| `Lancer-GaiaOpal-Mode-Simple.bat` | `GAIA_FORCE_UI_MODE=novice` |
| `Lancer-GaiaOpal-Mode-Expert.bat` | `GAIA_FORCE_UI_MODE=expert` |
| `Lancer-GaiaOpal-Standalone.bat` | `GAIA_STANDALONE=1`, mesh coupé, Ollama `127.0.0.1` |
| `Install-Gaia.bat` | Wrapper installateur (`installer/`) |

Absents de ce checkout : `Lancer-GaiaOpal-Avec-Ollama.bat`, `Lancer-GaiaOpal-Diag.bat`.

### Linux / Omarchy

| Lanceur | Effet |
|---------|--------|
| `./scripts/launch-gaia-opal.sh` | Boot unique. **Ne force plus** `DISPLAY=:1`, `xcb` ni `GAIA_NET_BACKEND=sim`. |
| `./scripts/launch-gaia-opal-standalone.sh` | Même env que le `.bat` standalone |
| `python3 gaia_opal_run.py` | Identique sans wrapper |
| `python3 os.py native` | Kernel + UI |
| `deploy/mini-pc/setup.sh` | Mini-PC (Qdrant, rust-core) — **non joué** ici |
| `deploy/tablette/setup.sh` | Tablette — **non joué** ici |

Headless / CI : `export QT_QPA_PLATFORM=offscreen` **avant** le lanceur.

Raccourci Bureau Windows : `python scripts/create_shortcut.py` (ou `Install-DesktopShortcut.ps1`) → `Lancer-GaiaOpal.bat`.

## PyInstaller EXE (Windows)

Entry point : **`gaia_opal.py`** (`build_opal.spec`) — boot kernel interne.  
**Non exécuté** dans l’audit cloud. Pas d’équivalent MSI Linux dans ce dépôt.

## Commandes `os.py` (ops, les deux OS)

| Commande | Effet |
|----------|--------|
| `native` | Boot kernel + UI PyQt6 uniquement |
| `web` | Boot kernel + uvicorn chat-first :8001 (`core.web_chat`, `GAIA_ALLOW_WEB=1`) |
| `start` | Boot kernel + web + native |
| `audit` | Gaialyzer (sans boot) |
| `status` | État kernel |
| `stop` | Arrêt |

## Bibliothèques natives

| OS | Fichier | Chargé par |
|----|---------|------------|
| Windows | `modules/gaia_network.dll` | `modules/gaia_ffi.native_lib_name()` |
| Linux | `modules/libgaia_network.so` | idem |
| macOS | `libgaia_network.dylib` | nom prévu, **fichier absent** du git |

Sous `GAIA_TEST_MODE=1` le FFI **ne charge pas** ces binaires.

## Règles d'import

Voir [`../CONTRIBUTING.md`](../CONTRIBUTING.md) : `PYTHONPATH` vide, `bootstrap.py` / `core/env_guard.py`.
