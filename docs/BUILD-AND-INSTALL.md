# Build et installation — Gaia-Opal / Ga-ia

**Version courante :** `1.0_Final` (fichier [`VERSION`](../VERSION) à la racine — source unique)

Même dépôt **Windows + Linux / Omarchy**. L’EXE / MSI / Inno Setup est **Windows seulement**. Linux : venv + `scripts/launch-gaia-opal.sh`, ou `deploy/mini-pc/` pour Qdrant/rust-core (**non buildé ici**).

| Artefact | OS | Nom |
|----------|-----|-----|
| EXE PyInstaller | Windows | `Gaia-Opal-1.0_Final` (`build_opal.spec`) — **non exécuté** ici |
| MSI / Inno | Windows | `Gaia-Opal-Setup-*.exe` — **non exécuté** ici |
| Native FFI | Windows + Linux | `gaia_network.dll` / `libgaia_network.so` (git) |

---

## Installateur complet (utilisateur final)

**Windows :**

```bat
Install-Gaia.bat
```

Ou après build MSI : `dist\installer\Gaia-Opal-Setup-1.2.0-opal.exe`

L'installateur configure automatiquement :
- **Gaia-Opal-`<version>`.exe** (application PyQt6)
- **Ollama** + modèle chat
- **FFmpeg** portable (caméra)
- **GAIA_BASE** (`%USERPROFILE%\Gaia` Windows ; Linux : `$HOME/Gaia` ou le clone)

Voir [`installer/README-INSTALLATION.md`](../installer/README-INSTALLATION.md) (chemins Windows **et** Linux).

---

## Artefacts

| Sortie | Commande | Chemin |
|--------|----------|--------|
| **Setup complet** | `installer\Build-Installer.ps1` | `dist/installer/Gaia-Opal-Setup-<version>.exe` |
| **EXE one-folder** | PyInstaller | `dist/Gaia-Opal-<version>/Gaia-Opal-<version>.exe` |
| **Sources lisibles** | inclus dans MSI | `GaiaOpal-Sources/` |

> Nom de l'exécutable : **`Gaia-Opal-<version>.exe`** (lu depuis `VERSION`), dossier **`Gaia-Opal-<version>`**.

---

## Build installateur (développeur)

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File installer\Build-Installer.ps1
```

Étapes manuelles :

```bat
pip install -r requirements.txt pyinstaller
pyinstaller build_opal.spec --noconfirm --clean
iscc installer\gaia_opal.iss /DMyAppVersion=1.2.0-opal
```

Prérequis build : Python 3.11, PyInstaller, [Inno Setup 6](https://jrsoftware.org/isdl.php).

---

## Build EXE seul

```bat
cd Gaia-Supervisor
set GAIA_BASE=%CD%
pyinstaller build_opal.spec --noconfirm --clean
```

Prérequis : venv avec PyQt6, PyInstaller. Le spec exclut cv2/torch (déployés à côté si besoin).

Contenu bundlé : `kernel/`, `core/`, `modules/`, `ui/`, `apps/`, `bootstrap.py`, `gaia.json`.

Entry point PyInstaller : **`gaia_opal.py`** (pas `gaia_app.py`).

---

## Installation utilisateur (MSI)

1. Exécuter `Gaia-Opal-Setup-*.exe`
2. Cocher **Installer Ollama + FFmpeg + configurer GAIA_BASE**
3. Lancer **Ga-ia** depuis le Bureau ou le menu Démarrer
4. Configurer `%USERPROFILE%\Gaia\config\gaia.json` si besoin (cluster, Ollama distant)

---

## Installation développeur (sources)

**Windows :** `Install-Gaia.bat`  
**Linux / Omarchy :**

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
export GAIA_BASE="$(pwd)"
./scripts/launch-gaia-opal.sh
```

---

## Lancement sans build

**Windows :** `Lancer-GaiaOpal.bat` (pythonw, sans console).  
**Linux / Omarchy :** `./scripts/launch-gaia-opal.sh`

---

## Tests après build

### Headless (les deux OS)

```bash
QT_QPA_PLATFORM=offscreen GAIA_SIM=1 GAIA_TEST_MODE=1 \
  python -m pytest tests/ -q -m "not slow and not network"
```

### GUI (Windows)

```bat
Lancer-Tests-GUI.bat
```

**Non exécuté** dans l’audit cloud. Le registre compte **34** apps (`apps/registry.py`), pas 21.

---

## Raccourci bureau

```bat
Creer-Bureau-Gaia.bat
```

---

## Dépannage

| Problème | Piste |
|----------|-------|
| EXE ne démarre pas | Lancer `python gaia_opal.py` pour voir la traceback |
| Ollama down | `ollama serve` (le `.bat` « Avec-Ollama » est **absent** de ce checkout) |
| Pas de Wi‑Fi réel | Normal en VM — mode SIM auto |
| Web :8001 refusé | `set GAIA_ALLOW_WEB=1` puis `python os.py web` (chat-first) |

---

## Rebuild FFI (crates `gaia-network`, `gaia-create`, `gaia-system`, `gaia-knowledge`)

Les crates exposent un ABI C (`crate-type = ["cdylib", "rlib"]`). Opal les charge via `modules/gaia_ffi.py` ; si le binaire manque, le pont retombe sur le module Python équivalent.

| Crate | Windows | Linux | Surface Opal |
|-------|---------|-------|--------------|
| `gaia-network` | `modules/gaia_network.dll` | `modules/libgaia_network.so` | Wi-Fi / BT / USB |
| `gaia-create` | `modules/gaia_create.dll` | `modules/libgaia_create.so` | Statut ComfyUI, rêves, voix |
| `gaia-system` | `modules/gaia_system.dll` | `modules/libgaia_system.so` | Télémétrie / diagnostic |
| `gaia-knowledge` | `modules/gaia_knowledge.dll` | `modules/libgaia_knowledge.so` | Recherche dossier (RAG local) |

Sous `GAIA_TEST_MODE=1` **aucun** binaire n’est chargé.

**Linux / Omarchy (agent CI inclus) :**

```bash
python scripts/build_dll.py
# un crate seulement :
python scripts/build_dll.py gaia-network
# équivalent :
cd rust && cargo build --release -p gaia-network -p gaia-create -p gaia-system -p gaia-knowledge
cp target/release/libgaia_*.so ../modules/
```

**Windows (PC-Puissance — à jouer par l’utilisateur, non exécuté dans l’audit cloud) :**

Prérequis : Rust stable (`rustup`) + MSVC Build Tools.

```bat
python scripts\build_dll.py
```

Ou à la main (PowerShell depuis la racine du dépôt) :

```bat
cd rust
cargo build --release -p gaia-network -p gaia-create -p gaia-system -p gaia-knowledge
copy /Y target\release\gaia_network.dll ..\modules\gaia_network.dll
copy /Y target\release\gaia_create.dll ..\modules\gaia_create.dll
copy /Y target\release\gaia_system.dll ..\modules\gaia_system.dll
copy /Y target\release\gaia_knowledge.dll ..\modules\gaia_knowledge.dll
```

Vérifier le pont :

```bat
python -c "from modules.gaia_ffi import dll_info; print(dll_info())"
```

Ne pas commettre une bibliothèque Linux sous le nom `.dll`. Les DLL Windows des crates create/system/knowledge ne sont pas produites dans l’audit cloud : les reconstruire sur PC-Puissance après `git pull`.
