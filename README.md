# ▌GAIA·SUPERVISOR / Gaia-Opal

Compagnon IA **local**, **offline-first**, privacy-first.  
UI native **Gaia-Opal** (hub d’apps) + kernel **Gaia-OS** — caméra, vision, voix, agenda, réseau, courriel. Les données restent sur la machine.

> Entrypoint unique recommandé : `Lancer-GaiaOpal-Avec-Ollama.bat`  
> Détails : [`docs/ENTRYPOINTS.md`](docs/ENTRYPOINTS.md) · état projet : [`ETAT-PROJET.md`](ETAT-PROJET.md) · **catalogue** : [`PRESENTATION-FONCTIONNALITES.md`](PRESENTATION-FONCTIONNALITES.md) · **bench CUDA/Verret** : [`BENCH-RAPPORT-CUDA-VERRET.md`](BENCH-RAPPORT-CUDA-VERRET.md)

## Principes

- **Offline-first** — Ollama en local (`127.0.0.1:11434`) ; pas de dépendance cloud pour le cœur.
- **Trust=0** — actions sensibles (mail send, wifi/bt force…) exigent confirmation humaine + jeton HMAC single-use.
- **Robustesse** — backends SIM pour tests headless ; Windows réel pour Wi‑Fi/BT sur PC.
- **Un boot** — `os.py native` → `gaia_opal.py` (plus de serveur web `:8001`).

## Feuille de route (synthèse Maj1)

| # | Fonctionnalité | État |
|---|---|---|
| M1 | Supervision caméra + vision | Livré |
| M2 | Reconnaissance faciale | Livré |
| M3 | Voix STT/TTS local | Livré |
| M4 | Agent quotidien (agenda, présence) | Livré |
| M5 | Multi-caméra MediaMTX | Reporté (matériel) |
| M6 | Mémoire & apprentissage RAG | Planifié |
| M7 | Présence proactive & alertes | Planifié |
| M8 | Multi-modalité documents | Planifié |
| M9 | Sécurité défensive locale (Trust=0) | En cours / partiellement livré |
| M10 | Companion unifié (Tailscale) | Planifié |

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
# Ensure Ollama (PC local uniquement)
powershell -File Ensure-Ollama.ps1 -Warm

# Hub natif
python os.py native
# → gaia_opal.py
```

> **Plus de `http://127.0.0.1:8001`** — `supervisor.py` / UI web sont désactivés.  
> `GaiaCurds.bat` / `Lancer-Supervisor.bat` **redirigent vers Opal**.  
> Escape dev only : `GAIA_ALLOW_WEB=1` (non supporté en usage normal).

## Architecture

| Couche | Rôle | Entrée |
|--------|------|--------|
| **Gaia-OS** | Boot kernel + services | `os.py` |
| **Gaia-Opal** | Hub UI native (14 apps) | `gaia_opal.py` via `os.py native` |
| **apps/** | Apps user-space | `apps/registry.py` |
| **ToolRegistry** | Outils scannés (`modules/`, `core/`) | `kernel/tool.py` |
| **modules/** | Backends métier | wifi/bt, mail, vision, voix… |
| **core/** | Commun (tokens, memory, skills…) | `core/confirm_tokens.py`, … |
| **Maj1/** | Kit d’injection LLM/RAG/Proxy | `Maj1/INJECT.md` |

### Apps Opal (hub)

Cube · Chat · Fichiers · Terminal · Agenda · Réseau · Courriel · Studio 3D · Rêves · Santé · GitHub · Vision · Voix · Maison

### Trust=0 (rappel)

| Action | Comportement |
|--------|----------------|
| `confirm_send` (mail) | Bloqué sans jeton ; jeton émis **après** Oui UI |
| `wifi_connect(..., force=True)` | Exige jeton ; échec Windows ≠ succès SIM |
| `bt_*(..., force=True)` | Exige jeton HMAC `bt_force` |
| Terminal | Refuse `force` / `confirm_send` / `module.function` |
| OAuth tokens | Pas de plaintext (keyring / DPAPI / AES) |

## Tests & benchmark

Journal vivant : [`TEST_LOG.md`](TEST_LOG.md) (une entrée = un run réel).

```bash
# Suite SIM (headless)
GAIA_SIM=1 GAIA_NET_BACKEND=sim QT_QPA_PLATFORM=offscreen \
  python -m pytest tests/ -q

# Benchmark fonctionnel (PASS/FAIL + latences)
GAIA_SIM=1 QT_QPA_PLATFORM=offscreen \
  python scripts/bench_features.py

# Bench full (CUDA status + 3D + Verret Wi‑Fi/BT)
python scripts/bench_gaia_full.py
```

## Réseau local (optionnel)

Lien RJ45 puissance ↔ Mini-PC :

| Rôle | IP |
|------|-----|
| PC puissance | `10.0.0.1` |
| Mini-PC (tête) | `10.0.0.2` |

Ollama pour Opal = **cette machine** (`127.0.0.1`), pas le mesh Mini-PC.

Partage SMB optionnel `GaiaShare` → `D:\Gaia\share` (scripts `Make-Share.ps1` / `Link-MiniPC.ps1` côté Maj1).

## Arborescence (essentiel)

```
Gaia-Supervisor/
├── os.py / gaia_opal.py     # boot + hub natif
├── apps/                    # panels Opal
├── modules/                 # outils métier
├── core/                    # tokens, memory, skills…
├── kernel/                  # OS services, ToolRegistry
├── Maj1/                    # injection stack LLM/RAG
├── scripts/bench_*.py
├── Lancer-GaiaOpal*.bat
├── GaiaCurds.bat            # redirige vers Opal (plus de :8001)
├── Ensure-Ollama.ps1
├── docs/ENTRYPOINTS.md
├── TEST_LOG.md
└── supervisor.py            # LEGACY web :8001 — désactivé (GAIA_ALLOW_WEB=1 only)
```

## Branches utiles

| Branche | Contenu |
|---------|---------|
| `Maj1` | Intégration hub + kit LLM |
| `cursor/maj1-trust0-fixes-4a04` | Trust=0 + bench (PR vers Maj1) |
| `cursor/fusion-totale-fonctionnel-4a04` | Fusion Maj1 × apps/bridges fonctionnels |
| `cursor/drop-web-8001-4a04` | Retrait UI web `:8001` |
| `cursor/bench-cuda-verret-4a04` | Bench + affichage apps + Trust=0 BT |

---
*Gaia · local · Trust=0 · Opal native · pas de :8001*
