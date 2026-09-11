# Ga-ia — Installation et utilisation

*Version 1.0_Final — **Windows et Linux / Omarchy**, même dépôt.*

L’installateur graphique MSI / Inno Setup est **Windows seulement**. Sur Linux / Omarchy on installe depuis les sources (venv + pip) ou via `deploy/mini-pc/` / `deploy/tablette/` (scripts **non exécutés** dans l’audit cloud).

## Installation rapide

### Option A — Installateur MSI (Windows, utilisateur final)

1. Télécharge `Gaia-Opal-Setup-1.0_Final.exe` (ou build local depuis [Releases](https://github.com/Eliian3009/Gaia-Supervisor/releases))
2. Lance l'installateur — coche **« Installer Ollama + FFmpeg + configurer GAIA_BASE »**
3. Ouvre **Ga-ia** depuis le Bureau ou le menu Démarrer

L'installateur configure automatiquement :

| Composant | Rôle |
|-----------|------|
| **Gaia-Opal-1.0_Final.exe** | Application bureau (PyQt6, offline) |
| **Ollama** | Moteur LLM local (chat, voix, vision) |
| **FFmpeg** | Flux caméra MJPEG |
| **GAIA_BASE** | `%USERPROFILE%\Gaia` — données, config, logs |

### Option B — Depuis les sources (développeur)

**Windows :**

```bat
git clone https://github.com/Eliian3009/Gaia-Supervisor.git
cd Gaia-Supervisor
Install-Gaia.bat
```

Installe : Python 3.11, venv, dépendances pip, Ollama, FFmpeg, config, raccourcis. **Non exécuté** dans l’audit cloud Linux.

**Linux / Omarchy :**

```bash
git clone https://github.com/Eliian3009/Gaia-Supervisor.git
cd Gaia-Supervisor
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
export GAIA_BASE="$(pwd)"
./scripts/launch-gaia-opal.sh
```

Ollama / FFmpeg : paquets distro (`pacman` sur Omarchy/Arch, ou installeurs officiels). Mini-PC (Qdrant + rust-core) : voir [`../deploy/mini-pc/README.md`](../deploy/mini-pc/README.md) — **non validé** ici.

### Option C — Lancement sans installateur

**Windows :**

```bat
pip install -r requirements.txt
Lancer-GaiaOpal.bat
```

(`Lancer-GaiaOpal-Avec-Ollama.bat` est **absent** de ce checkout — lancer `ollama serve` à part.)

**Linux / Omarchy :**

```bash
pip install -r requirements.txt
python3 gaia_opal_run.py
```

---

## Prérequis détaillés

Voir [`prerequisites.json`](prerequisites.json) pour le manifeste Windows.

| Composant | Obligatoire | Version | Notes |
|-----------|-------------|---------|-------|
| Windows 10/11 **ou** Linux / Omarchy | ✓ | Win 22H2+ ; Linux x86-64 | Même code ; MSI Windows only |
| Python | Dev / Linux | 3.11 ou 3.12 | `Setup-Gaia.ps1` / winget **ou** venv |
| PyQt6 | ✓ (UI) | ≥6.6 | pip |
| Ollama | Chat | latest | optionnel |
| FFmpeg | Caméra | distro / portable Windows | optionnel |
| OpenCV | Optionnel | 4.9.0.80 | pip (`requirements.txt`) |
| Qdrant | Mini-PC RAG | docker `:6333` | **off** par défaut dans `gaia.json` |

**Modèles Ollama** (cités par l’installateur Windows, non tirés ici) :
- `nemotron-nano:9b` — chat par défaut (docs installateur)
- `qwen2.5:3b` — fallback léger

---

## Lancement

| Mode | Windows | Linux / Omarchy |
|------|---------|-----------------|
| Défaut | `Lancer-GaiaOpal.bat` | `./scripts/launch-gaia-opal.sh` |
| Famille (simple) | `Lancer-GaiaOpal-Mode-Simple.bat` | `GAIA_FORCE_UI_MODE=novice python3 gaia_opal_run.py` |
| Expert (**34** apps) | `Lancer-GaiaOpal-Mode-Expert.bat` | `GAIA_FORCE_UI_MODE=expert python3 gaia_opal_run.py` |
| Isolé (mesh coupé) | `Lancer-GaiaOpal-Standalone.bat` | `./scripts/launch-gaia-opal-standalone.sh` |
| Installé (MSI) | Menu Démarrer → Gaia-Opal | — (pas de MSI Linux) |

---

## Données (`GAIA_BASE`)

| OS | Défaut après install / repli |
|----|------------------------------|
| Windows (MSI) | `%USERPROFILE%\Gaia` |
| Windows (dernier recours crash_guard) | `%SystemDrive%\Gaia` |
| Linux / Omarchy | `$HOME/Gaia` ou racine du dépôt si `GAIA_BASE` exporté |

```
{GAIA_BASE}/
├── config/gaia.json     # configuration unique
├── config/email.json    # identifiants chiffrés (optionnel)
├── state/               # état réseau, UI
├── faces/               # reconnaissance faciale
├── models/              # modèles locaux
├── memory/              # mémoire agent
├── logs/                # journaux
└── agenda/              # calendrier
```

Exemple `config/gaia.json` (adapter le `base`) :

```json
{
  "base": "C:\\Users\\Vous\\Gaia",
  "ui_mode": "novice",
  "ollama_base": "http://127.0.0.1:11434",
  "chat_model": "nemotron-nano:9b",
  "node_pc_ip": "10.0.0.1",
  "node_minipc_ip": "10.0.0.2"
}
```

Linux : `"base": "/home/vous/Gaia"` (ou le chemin du clone).

---

## Reconfigurer les prérequis (Windows)

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File installer\Setup-Gaia.ps1 -Mode PostInstall
```

Options utiles :
- `-SkipOllama` — ne pas toucher à Ollama
- `-SkipFFmpeg` — ne pas télécharger FFmpeg
- `-SkipModels` — ne pas pull les modèles
- `-GaiaBase "D:\Gaia"` — autre emplacement données

---

## Build installateur (développeur, Windows)

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File installer\Build-Installer.ps1
```

Produit :
- `dist\Gaia-Opal-<version>\Gaia-Opal-<version>.exe`
- `dist\installer\Gaia-Opal-Setup-*.exe`

Prérequis build : Python 3.11, PyInstaller, [Inno Setup 6](https://jrsoftware.org/isdl.php). **Non exécuté** ici.

---

## Dépannage

| Problème | Windows | Linux / Omarchy |
|----------|---------|-----------------|
| Chat ne répond pas | `ollama serve` (le `.bat` « Avec-Ollama » est absent) | `ollama serve` ; URL `127.0.0.1:11434` ou `10.0.0.1:11434` |
| Modèle absent | `ollama pull nemotron-nano:9b` | idem |
| Caméra vide | `ffmpeg\ffmpeg-8.1.2-essentials_build\bin\ffmpeg.exe` | `ffmpeg` du système |
| UI ne démarre pas | `python gaia_opal.py` | `QT_QPA_PLATFORM=offscreen` uniquement en CI ; sur bureau ne pas forcer `:1` |
| Wi-Fi simulé | Normal en VM | `GAIA_NET_BACKEND=sim` pour tests seulement |

---

## Suite

- [`../docs/BUILD-AND-INSTALL.md`](../docs/BUILD-AND-INSTALL.md) — build détaillé
- [`../docs/GETTING-STARTED.md`](../docs/GETTING-STARTED.md) — premiers pas
- [`../docs/CONFIG.md`](../docs/CONFIG.md) — configuration complète
- [`../docs/APPS.md`](../docs/APPS.md) — **34** applications
- [`../README.md`](../README.md) — réseau / dual-OS
