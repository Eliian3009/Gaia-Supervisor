# Build et installation — Gaia-Opal / Ga-ia

**Version courante :** `2.0.0-opal` (fichier [`VERSION`](../VERSION) à la racine — source unique)

| Artefact | Nom |
|----------|-----|
| EXE | `Gaia-Opal-1.2.0-opal.exe` |
| MSI | `Gaia-Opal-Setup-1.2.0-opal.exe` |
| UI | titre fenêtre · sidebar · mode simple · colonne état |

---

## Installateur complet (utilisateur final)

```bat
Install-Gaia.bat
```

Ou après build MSI : `dist\installer\Gaia-Opal-Setup-1.2.0-opal.exe`

L'installateur configure automatiquement :
- **Gaia-Opal-`<version>`.exe** (application PyQt6)
- **Ollama** + modèle chat
- **FFmpeg** portable (caméra)
- **GAIA_BASE** (`%USERPROFILE%\Gaia`)

Voir [`installer/README-INSTALLATION.md`](../installer/README-INSTALLATION.md).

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

```bat
Install-Gaia.bat
```

Installe Python 3.11, venv, `requirements.txt`, Ollama, FFmpeg, GAIA_BASE, raccourcis.

---

## Lancement sans build

```bat
Lancer-GaiaOpal.bat
```

Définit `GAIA_BASE` sur le dépôt et lance `os.py native` via `pythonw` (sans console).

---

## Tests après build

### Headless

```bat
python scripts\review_loop.py
```

### GUI (Windows)

```bat
Lancer-Tests-GUI.bat
```

Vérifie : registre 21 apps, construction des panneaux PyQt6, contrat réseau.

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
| Ollama down | `Lancer-GaiaOpal-Avec-Ollama.bat` |
| Pas de Wi‑Fi réel | Normal en VM — mode SIM auto |
| Web :8001 refusé | `set GAIA_ALLOW_WEB=1` avant `supervisor.py` |
