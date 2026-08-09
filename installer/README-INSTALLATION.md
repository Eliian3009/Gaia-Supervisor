# Ga-ia — Installation et utilisation

*Version 1.2.0-opal — installateur complet Windows*

## Installation rapide

### Option A — Installateur MSI (recommandé, utilisateur final)

1. Télécharge `Gaia-Opal-Setup-1.2.0-opal.exe` (ou build local)
2. Lance l'installateur — coche **« Installer Ollama + FFmpeg + configurer GAIA_BASE »**
3. Ouvre **Ga-ia** depuis le Bureau ou le menu Démarrer

L'installateur configure automatiquement :

| Composant | Rôle |
|-----------|------|
| **Gaia-Opal-1.2.0-opal.exe** | Application bureau (PyQt6, offline) |
| **Ollama** | Moteur LLM local (chat, voix, vision) |
| **FFmpeg** | Flux caméra MJPEG |
| **GAIA_BASE** | `%USERPROFILE%\Gaia` — données, config, logs |

### Option B — Depuis les sources (développeur)

```bat
git clone https://github.com/Eliian3009/Gaia-Supervisor.git
cd Gaia-Supervisor
Install-Gaia.bat
```

Installe : Python 3.11, venv, dépendances pip, Ollama, FFmpeg, config, raccourcis.

### Option C — Lancement sans installateur

```bat
pip install -r requirements.txt
Lancer-GaiaOpal-Avec-Ollama.bat
```

---

## Prérequis détaillés

Voir [`prerequisites.json`](prerequisites.json) pour le manifeste complet.

| Composant | Obligatoire | Version | Installé par |
|-----------|-------------|---------|--------------|
| Windows 10/11 | ✓ | 22H2+ | — |
| Python | Dev seulement | 3.11 | `Setup-Gaia.ps1` / winget |
| PyQt6 | ✓ | ≥6.6 | pip / EXE bundlé |
| Ollama | ✓ | latest | `Setup-Gaia.ps1` / winget |
| FFmpeg | Recommandé | 8.1.2 | `Setup-Gaia.ps1` (portable) |
| OpenCV | Optionnel | 4.9.0.80 | pip (`requirements.txt`) |

**Modèles Ollama** (téléchargés à l'installation) :
- `nemotron-nano:9b` — chat par défaut
- `qwen2.5:3b` — fallback léger

---

## Lancement

| Mode | Commande |
|------|----------|
| **Famille (simple)** | `Lancer-GaiaOpal-Mode-Simple.bat` ou raccourci Bureau **Ga-ia** |
| **Expert (21 apps)** | `Lancer-GaiaOpal-Mode-Expert.bat` |
| **Avec Ollama warm** | `Lancer-GaiaOpal-Avec-Ollama.bat` |
| **Installé (MSI)** | Menu Démarrer → Gaia-Opal |

---

## Données (`GAIA_BASE`)

Racine par défaut après installation MSI : **`%USERPROFILE%\Gaia`**

```
%USERPROFILE%\Gaia\
├── config\gaia.json     # configuration unique
├── config\email.json    # identifiants chiffrés (optionnel)
├── state\               # état réseau, UI
├── faces\               # reconnaissance faciale
├── models\              # modèles locaux
├── memory\              # mémoire agent
├── logs\                # journaux
└── agenda\              # calendrier
```

Exemple `config/gaia.json` :

```json
{
  "base": "C:\\Users\\Vous\\Gaia",
  "ui_mode": "novice",
  "ollama_base": "http://127.0.0.1:11434",
  "chat_model": "nemotron-nano:9b"
}
```

---

## Reconfigurer les prérequis

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File installer\Setup-Gaia.ps1 -Mode PostInstall
```

Options utiles :
- `-SkipOllama` — ne pas toucher à Ollama
- `-SkipFFmpeg` — ne pas télécharger FFmpeg
- `-SkipModels` — ne pas pull les modèles
- `-GaiaBase "D:\Gaia"` — autre emplacement données

---

## Build installateur (développeur)

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File installer\Build-Installer.ps1
```

Produit :
- `dist\Gaia-Opal-<version>\Gaia-Opal-<version>.exe`
- `dist\installer\Gaia-Opal-Setup-1.2.0-opal.exe`

Prérequis build : Python 3.11, PyInstaller, [Inno Setup 6](https://jrsoftware.org/isdl.php).

---

## Dépannage

| Problème | Solution |
|----------|----------|
| Chat ne répond pas | `Lancer-GaiaOpal-Avec-Ollama.bat` ou `ollama serve` |
| Modèle absent | `ollama pull nemotron-nano:9b` |
| Caméra vide | Vérifier `ffmpeg\ffmpeg-8.1.2-essentials_build\bin\ffmpeg.exe` |
| EXE ne démarre pas | `python gaia_opal.py` pour voir l'erreur |
| Wi-Fi simulé | Normal en VM — module Réseau en mode simulation |

---

## Suite

- [`../docs/BUILD-AND-INSTALL.md`](../docs/BUILD-AND-INSTALL.md) — build détaillé
- [`../docs/GETTING-STARTED.md`](../docs/GETTING-STARTED.md) — premiers pas
- [`../docs/CONFIG.md`](../docs/CONFIG.md) — configuration complète
- [`../docs/APPS.md`](../docs/APPS.md) — 21 applications
