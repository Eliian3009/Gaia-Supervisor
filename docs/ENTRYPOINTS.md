# Entrypoints Gaia-OS / Gaia-Opal — v1.0_Final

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
            → gaia_opal.py     (GaiaOpalWindow PyQt6, stderr → logs/gaia-ui-stderr.log)

python os.py native            # seul : kernel + UI (stderr loggé, pas DEVNULL)
```

Toute la chaîne vise le Python du `{GAIA_BASE}/.venv`.

**Windows — paire stub+base (attendu, pas deux Gaia)** : `.venv\Scripts\python.exe`
(~268 KB) est un *venvlauncher*. Il lit `pyvenv.cfg` `home = C:\Program Files\Python311`
et `CreateProcess` le CPython de base **pour le même script**. Task Manager / WMI
montre donc une paire venv + `Program Files\Python311` par `Popen`. Ce n’est **pas**
deux runtimes Gaia séparés. Critère de done : fenêtre Qt `Gaia-Opal · …`
(`MainWindowHandle` ≠ 0 sur le process `gaia_opal.py` qui tourne vraiment, souvent
l’enfant Python311), pas l’absence de PID Program Files.

Optionnel : `python-gaia.exe` (copie CPython sous `.venv`) ou
`sys._base_executable` pour un seul PID visible.

Smoke sans GUI (enfant `sys.executable` sous `.venv`) :

```bash
python scripts/smoke_boot_interpreters.py
```

Si la fenêtre Qt n’apparaît pas : `logs/gaia-ui-stderr.log` (tee UI, messages Qt,
`winId=`, `geo=`, `platform=`, `qpa=`, `thème=`) et `logs/gaia_crash.log` (crash_guard,
y compris `winId=0`).

Look canonique (cuivre/noir glassmorphism) : thème **Orange Rouille**
(`wasteland: True`, `THEME_DEFAULT`) + skin **rail-contextuel** (`DEFAULT_SKIN`).
Le boot lit `cfg('ui_theme')` puis `cfg('theme')` ; un cycle de thème écrit les
deux clés. Navigation expert : **rail vertical gauche** (`ui/expert_sidebar.py`,
284 px) — plus les 2 rangées `NavTwoTier` en haut (UI-001). Mode simple (chrome
Cube masqué) : `Lancer-GaiaOpal-Mode-Simple.bat` (`GAIA_FORCE_UI_MODE=novice`).
V94 dans la roadmap = studio création (image+3D+voix), pas une maquette de layout.

Après `Kernel prêt — démarrage UI.` (ancien `main()`, kernel **avant** `show()`)
la fenêtre peut rester invisible pendant Gaialyzer. Le `main()` actuel affiche
un placeholder **avant** le kernel, puis `Kernel prêt — UI visible.`

Causes fréquentes (session console interactive, **pas** Session 0) :

- Splash `WindowStaysOnTopHint` encore devant (auto-close 9 s) — l’UI touche
  `{GAIA_BASE}/.gaia_splash_done` dès `QApplication`.
- `QT_QPA_PLATFORM=offscreen` / `minimal` (reste de CI) — forcé à `windows`.
- Fenêtre hors écran (`geo=` négatif) — clamp sur `availableGeometry`.
- `QFontDatabase: Cannot find font directory …/PyQt6/Qt6/lib/fonts` — le
  dossier est créé, `QT_QPA_FONTDIR` posé. `propagateSizeHints()` est un
  warning QPA Windows, pas fatal.
- `peer_ip` vide (standalone) : warning config, plus ERROR de boot.
- `PROCESSES is not defined` (crash 2026-09-05) : `PROCESSES = []` est assigné
  **avant** le `try`/`finally` de `gaia_opal_run.py`.

Session distante sans bureau interactif : le HWND peut rester 0 — session locale
ou `GAIA_OPAL_CONSOLE=1`.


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
