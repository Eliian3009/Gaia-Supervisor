# ▌GAIA·SUPERVISOR / Gaia-Opal

Compagnon IA **local**, **offline-first**, privacy-first.  
UI native **Gaia-Opal** (hub d’apps) + kernel **Gaia-OS** — caméra, vision, voix, agenda, réseau, courriel. Les données restent sur la machine.

> Entrypoint recommandé : `Lancer-GaiaOpal-Avec-Ollama.bat`  
> Détails : [`docs/ENTRYPOINTS.md`](docs/ENTRYPOINTS.md) · catalogue : [`PRESENTATION-FONCTIONNALITES.md`](PRESENTATION-FONCTIONNALITES.md)

## Principes

- **Offline-first** — Ollama en local (`127.0.0.1:11434`) ; pas de dépendance cloud pour le cœur.
- **Trust=0** — actions sensibles (mail send, wifi/bt force…) exigent confirmation humaine + jeton HMAC single-use.
- **Robustesse** — backends SIM pour tests headless ; Windows réel pour Wi‑Fi/BT sur PC.
- **Un boot** — `os.py native` → `gaia_opal.py` (plus de serveur web `:8001` en usage normal).

## Feuille de route

| # | Fonctionnalité | État |
|---|---|---|
| M1 | Supervision caméra + vision (MJPEG/FFmpeg) | Livré |
| M2 | Reconnaissance faciale (Haar + faceNet) | Livré |
| M3 | Voix STT/TTS local (faster-whisper, Piper) | Livré |
| M4 | Agent quotidien (agenda, présence) | Livré |
| M5 | Multi-caméra (MediaMTX RTSP/WebRTC) | Reporté (matériel) |
| M6 | Interface PyQt6 desktop — **Gaia-Opal** | Livré |
| M7 | Présence proactive & alertes | Livré |
| M8 | Multi-modalité & documents (RAG) | Planifié / partiel |
| M9 | Sécurité défensive locale (Trust=0) | En cours / partiellement livré |
| M10 | Companion unifié (Tailscale / agents) | Livré |
| M11 | Mémoire & apprentissage (RAG vault) | Livré |

## Démarrage (Windows)

Prérequis : Python 3.11+ (venv recommandé `D:\Gaia\.venv`), [Ollama](https://ollama.com) local, PyQt6.

```bat
:: Recommandé — démarre Ollama si besoin, puis Opal
Lancer-GaiaOpal-Avec-Ollama.bat

:: Ou Opal seul (si Ollama déjà up)
Lancer-GaiaOpal.bat
```

Équivalent manuel :

```bash
powershell -File Ensure-Ollama.ps1 -Warm
python os.py native
# → gaia_opal.py
```

> **`http://127.0.0.1:8001` n’est plus le chemin normal** — `supervisor.py` / UI web sont désactivés sans escape.  
> `GaiaCurds.bat` / `Lancer-Supervisor.bat` **redirigent vers Opal**.  
> Escape dev only : `GAIA_ALLOW_WEB=1`.

## Architecture

| Couche | Rôle | Entrée |
|--------|------|--------|
| **Gaia-OS** | Boot kernel + services | `os.py` |
| **Gaia-Opal** | Hub UI native | `gaia_opal.py` via `os.py native` |
| **apps/** | Apps user-space | `apps/registry.py` |
| **ToolRegistry** | Outils scannés | `kernel/tool.py` |
| **modules/** | Backends métier | wifi/bt, mail, vision, voix… |
| **core/** | Commun (tokens, memory…) | `core/confirm_tokens.py`, … |

### Apps Opal (hub)

Cube · Chat · Fichiers · Terminal · Agenda · Réseau · Courriel · Studio 3D · Rêves · Santé · GitHub · Vision · Voix · Maison

### Trust=0 (rappel)

| Action | Comportement |
|--------|----------------|
| `confirm_send` (mail) | Bloqué sans jeton ; jeton émis **après** Oui UI |
| `wifi_connect(..., force=True)` | Exige jeton HMAC ; échec Windows ≠ succès SIM |
| `bt_*(..., force=True)` | Exige jeton HMAC `bt_force` |
| Terminal | Refuse `force` / `confirm_send` / `module.function` |
| OAuth tokens | Pas de plaintext (keyring / DPAPI / AES) |

## Tests

Journal vivant : [`TEST_LOG.md`](TEST_LOG.md) (une entrée = un run réel), s’il est présent sur la branche.

```bash
GAIA_SIM=1 GAIA_NET_BACKEND=sim QT_QPA_PLATFORM=offscreen \
  python -m pytest tests/ -q
```

## Réseau local (optionnel)

| Rôle | IP |
|------|-----|
| PC puissance | `10.0.0.1` |
| Mini-PC (tête) | `10.0.0.2` |

Ollama pour Opal = **cette machine** (`127.0.0.1`).

## Branches utiles

| Branche | Contenu |
|---------|---------|
| `main` | Ligne principale (README GitHub) |
| `Maj1` | Intégration hub + kit LLM |
| `cursor/bench-cuda-verret-4a04` | Bench CUDA/Verret + affichage apps + Trust=0 (PR → Maj1) |

---
*Gaia · local · Trust=0 · Opal native · pas de :8001*
