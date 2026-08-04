# Build et installation — Gaia-Opal

## Artefacts

| Sortie | Commande | Chemin |
|--------|----------|--------|
| **EXE one-folder** | PyInstaller | `dist/Gaia-Opal/Gaia-Opal.exe` |
| **MSI / Setup** | Inno Setup | `dist/installer/Gaia-Opal-Setup.exe` |
| **Sources lisibles** | inclus dans MSI | `GaiaOpal-Sources/` |

> Nom exact de l'exécutable : **`Gaia-Opal.exe`** (avec tiret), dossier **`Gaia-Opal`**.

---

## Build EXE (développeur)

```bat
cd Gaia-Supervisor
set GAIA_BASE=%CD%
pyinstaller build_opal.spec --noconfirm --clean
```

Prérequis : venv avec PyQt6, PyInstaller. Le spec exclut cv2/torch (déployés à côté si besoin).

Contenu bundlé : `kernel/`, `core/`, `modules/`, `ui/`, `apps/`, `bootstrap.py`, `gaia.json`.

Entry point PyInstaller : **`gaia_opal.py`** (pas `gaia_app.py`).

---

## Build MSI (Inno Setup)

```bat
iscc installer\gaia_opal.iss
```

Voir aussi `installer/README-INSTALLATION.md`.

---

## Installation utilisateur

1. Exécuter `Gaia-Opal-Setup.exe`
2. Lancer `Gaia-Opal.exe` depuis le menu Démarrer ou le bureau
3. Configurer `{GAIA_BASE}/config/gaia.json` si besoin (cluster, Ollama distant)

Données par défaut : dossier d'installation ou `GAIA_BASE` défini par l'installateur.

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
