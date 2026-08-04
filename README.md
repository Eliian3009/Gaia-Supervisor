# ▌GAIA-OS / Gaia-Opal — v1.0.0-opal

**Gaia-OS** est le noyau local (kernel, services, ToolRegistry). **Gaia-Opal** est l'interface bureau native — compagnon IA **offline**, **Trust=0**, **100 % français**, **sans page web** par défaut.

> **Tag :** `v1.0.0-opal` · **EXE :** `Gaia-Opal.exe` · **Entry UI :** `gaia_opal.py`  
> **Doc complète :** [`docs/README.md`](docs/README.md) · **Statut :** [`ETAT-PROJET.md`](ETAT-PROJET.md)

---

## ✨ Principes

| Principe | Détail |
|----------|--------|
| **Offline-first** | Modèles et données sous `GAIA_BASE` — aucun cloud obligatoire |
| **Trust=0** | Aucune action réseau/mail sans confirmation humaine |
| **UI native** | PyQt6 — 21 apps, 3 colonnes — pas de `:8001` en usage normal |
| **Robustesse** | Mode SIM auto si matériel absent |
| **Langue** | Interface 100 % française |

---

## 🖥️ Interface — 3 colonnes

```
┌──────────────┬─────────────────────────┬──────────────────┐
│   GAUCHE     │        CENTRE           │     DROITE       │
│   21 apps    │   apps/*/panel.py       │  status_column   │
│   (sidebar)  │   contenu du module     │  CPU · réseau ·  │
│              │                         │  cluster · USB   │
└──────────────┴─────────────────────────┴──────────────────┘
```

---

## 🚀 Démarrage (Windows)

| Utilisateur | Développeur |
|-------------|-------------|
| `Lancer-GaiaOpal.bat` | `set GAIA_BASE=%CD%` puis `python gaia_opal.py` |
| `Gaia-Opal.exe` (après build) | `python os.py native` |
| `Lancer-GaiaOpal-Avec-Ollama.bat` | `Lancer-Tests-GUI.bat` (tests PyQt6) |

**Boot :** `bootstrap` → `error_log` → réseau (SIM auto) → `kernel.boot_os()` → PyQt6

> Web legacy : `set GAIA_ALLOW_WEB=1` puis `python supervisor.py` — [docs/LEGACY.md](docs/LEGACY.md)

### Prérequis

- Python 3.11 + PyQt6 + Ollama local
- Venv : `.venv` dans le dépôt ou `%GAIA_BASE%\.venv`
- FFmpeg (vision) · ne pas utiliser le venv Hermes (cv2 5.x)

---

## 📱 21 applications

Registre : `apps/registry.py` — liste complète : [`docs/APPS.md`](docs/APPS.md)

cube · chat · autopilot · skills · codegraph · deploy · sense · world · fleet · files · terminal · agenda · **network** · **mail** · studio3d · dreams · health · github · vision · voice · home

---

## 🛠️ ToolRegistry

~**151 outils** auto-découverts au boot (`kernel/tool.py`). Inventaire : `REGISTRE.md`, `apps/tool_catalog.py`

---

## 🌐 Réseau · Courriel · Cluster

- **Réseau** : SIM / matériel réel / Forcer (Trust=0) — `apps/network/panel.py`
- **Courriel** : brouillons + SMTP optionnel — OAuth Microsoft v1.1
- **Cluster RJ45** : `10.0.0.1` ↔ `10.0.0.2` — scripts `Link-MiniPC.ps1`, etc.

Détails : [`docs/CONFIG.md`](docs/CONFIG.md), [`docs/TRUST-AND-SECURITY.md`](docs/TRUST-AND-SECURITY.md)

---

## 📂 Arborescence (résumé)

```text
Gaia-Supervisor/
├── gaia_opal.py          ★ UI native
├── os.py                 ★ Boot Gaia-OS
├── apps/                 21 panneaux (registry.py)
├── ui/status_column.py   Colonne droite
├── kernel/               boot, ToolRegistry, node
├── core/                 gaia_common, confirm_tokens
├── modules/              ~70 modules métier
├── docs/                 Documentation vivante
├── installer/            MSI Inno Setup
└── build_opal.spec       → dist/Gaia-Opal/Gaia-Opal.exe
```

Données runtime : `{GAIA_BASE}/config/gaia.json` — voir [docs/CONFIG.md](docs/CONFIG.md)

---

## 🧪 Tests

```bat
Lancer-Benchmark.bat              rem boucle complète (review + bench + tests)
Lancer-Tests-GUI.bat              rem Windows + PyQt6 (21 panneaux)
python scripts/benchmark_loop.py  rem idem benchmark (Linux/CI)
python scripts/review_loop.py     rem relecture seule
python os.py audit                rem Gaialyzer
```

---

## 📚 Documentation

| Document | Contenu |
|----------|---------|
| [**docs/README.md**](docs/README.md) | Index documentation Gaia-OS |
| [docs/GETTING-STARTED.md](docs/GETTING-STARTED.md) | Installation et lancement |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Couches et boot |
| [docs/tuto/TUTO-GAIA-OS-OPAL.md](docs/tuto/TUTO-GAIA-OS-OPAL.md) | Tutoriel illustré |
| [archives/REFERENCE-Gaia-Opal-v1.0.0-opal.txt](archives/REFERENCE-Gaia-Opal-v1.0.0-opal.txt) | Référence figée v1.0 |
| [REVIEW-BOUCLE-latest.md](REVIEW-BOUCLE-latest.md) | Dernière relecture |

---

*Gaia-OS v1.0.0-opal · 21 apps · ~151 outils · UI française · native-first*
