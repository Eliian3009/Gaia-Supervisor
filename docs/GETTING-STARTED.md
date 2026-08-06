# Démarrage — Gaia-OS / Gaia-Opal

## Prérequis (Windows)

| Composant | Détail |
|-----------|--------|
| **OS** | Windows 10/11 (cible principale) |
| **Python** | 3.11 — venv recommandé (`.venv` dans le dépôt ou `D:\Gaia\.venv`) |
| **PyQt6** | Interface native (`pip install PyQt6`) |
| **Ollama** | Local `http://127.0.0.1:11434` — modèles : `nemotron-nano:9b`, `gemma4:12b`, etc. |
| **FFmpeg** | Vision / caméra (optionnel selon apps) |

> **PYTHONPATH** : laisser vide. `bootstrap.py` et `core/env_guard.py` gèrent les chemins. Ne pas lancer depuis un venv Hermes (cv2 5.x incompatible).

---

## Lancement utilisateur

**Mode simple (recommandé — comme le PDF tutoriel)** :

```bat
Lancer-GaiaOpal-Mode-Simple.bat
```

Équivalent :

```bat
Lancer-GaiaOpal.bat
```

**Mode expert** (21 modules, sidebar groupée) :

```bat
Lancer-GaiaOpal-Mode-Expert.bat
```

Équivalent manuel :

```bat
set GAIA_BASE=C:\chemin\vers\Gaia-Supervisor
pythonw os.py native
```

L'installateur MSI place `Gaia-Opal.exe` dans `Program Files` :

```bat
dist\Gaia-Opal\Gaia-Opal.exe
```

---

## Lancement développeur

```bat
cd Gaia-Supervisor
set GAIA_BASE=%CD%
python gaia_opal.py
```

Avec Ollama préchauffé :

```bat
Lancer-GaiaOpal-Avec-Ollama.bat
```

---

## Séquence de boot (chemin recommandé)

```
Lancer-GaiaOpal.bat
  → GAIA_BASE = racine du dépôt
  → os.py native
      → kernel.boot_os()          # ToolRegistry, services
      → subprocess gaia_opal.py
          → error_log
          → réseau SIM auto si pas de matériel
          → kernel.boot_os()      # idempotent si kernel déjà actif
          → GaiaOpalWindow (PyQt6)
```

> **Note :** `gaia_opal.py` peut aussi être lancé directement (dev) ; il appelle `_boot_kernel()` lui-même.

---

## Interface — 3 colonnes

| Colonne | Contenu |
|---------|---------|
| **Gauche** | 21 modules (sidebar) |
| **Centre** | Panneau actif (`apps/*/panel.py`) |
| **Droite** | État permanent (`ui/status_column.py`) : CPU/RAM/GPU, cluster, Wi‑Fi/BT, périphériques |

---

## Données et configuration

Toutes les données vivent sous **`GAIA_BASE`** (voir [CONFIG.md](CONFIG.md)) :

```text
{GAIA_BASE}/
├── config/gaia.json       # config unique (cfg/set_cfg)
├── config/email.json      # identifiants chiffrés (optionnel)
├── state/network_sim.json # état SIM réseau
├── faces/, models/, memory/, logs/, agenda/
```

Exemple installation classique : `C:\Gaia` ou `%SystemDrive%\Gaia` si le dossier existe.

---

## Tests

### Headless (Linux / CI)

```bash
python scripts/review_loop.py
python tests/test_network_bt_sim.py
```

### GUI (Windows + PyQt6)

```bat
Lancer-Tests-GUI.bat
```

Ou :

```bat
set GAIA_BASE=%CD%
set PYTHONPATH=.;core;modules;kernel;tests
pytest tests/test_apps_smoke.py -v
```

Skip forcé : `set GAIA_SKIP_GUI_TESTS=1`

---

## Mode web legacy (déconseillé)

```bat
set GAIA_ALLOW_WEB=1
python supervisor.py
```

Par défaut `supervisor.py` **refuse** de démarrer sans cette variable.

---

## Suite

- [ARCHITECTURE.md](ARCHITECTURE.md) — couches système
- [APPS.md](APPS.md) — les 21 applications
- [tuto/TUTO-GAIA-OS-OPAL.md](tuto/TUTO-GAIA-OS-OPAL.md) — tutoriel illustré
