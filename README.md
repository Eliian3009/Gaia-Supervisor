# ▌GAIA-OS / Gaia-Opal — v1.1.1-opal (DRAFT)

**Gaia-OS** est le noyau local (kernel, services, ToolRegistry). **Gaia-Opal** est l'interface bureau native — compagnon IA **offline**, **Trust=0**, **100 % français**, **sans page web** par défaut.

> **Version dev :** `v1.1.1-opal` (DRAFT — tag après validation terrain)  
> **EXE :** `Gaia-Opal.exe` · **Entry UI :** `gaia_opal.py`  
> **Doc complète :** [`docs/README.md`](docs/README.md) · **Statut :** [`ETAT-PROJET.md`](ETAT-PROJET.md)

---

## ✨ Principes

| Principe | Détail |
|----------|--------|
| **Offline-first** | Modèles et données sous `GAIA_BASE` — aucun cloud obligatoire |
| **Trust=0** | Aucune action réseau/mail/deploy sans confirmation humaine ou Autopilot explicite |
| **UI native** | PyQt6 — 21 apps, 3 colonnes — pas de `:8001` en usage normal |
| **Langage courant** | Chat NL → outils via `core/nl_intents.py` (21 modules) |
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

### Chat en langage courant

Phrases du type *« scan wifi »*, *« ouvre le courriel »*, *« déploie sur prod »* sont routées vers les outils correspondants :

- Routeur : [`core/nl_intents.py`](core/nl_intents.py) — 21 modules, extraction de paramètres
- Intégration chat : [`gaia_chat.py`](gaia_chat.py) (`try_nl_intent()` avant Ollama)
- Autopilot : [`modules/agent_loop.py`](modules/agent_loop.py) (`resolve_goal()`)
- Tests : [`tests/test_nl_intents.py`](tests/test_nl_intents.py)

> Les outils mutatifs (mail, deploy, Wi-Fi force…) restent bloqués en chat Trust=0 — voir Trust ci-dessous.

---

## 🔒 Trust & sécurité

| Mode | Comportement |
|------|--------------|
| **Trust=0** (défaut) | Chat, Terminal et UI interactifs — pas de mutation silencieuse |
| **confirm_token** | Mail, réseau (forcer) — `QMessageBox` + jeton HMAC (`core/confirm_tokens.py`) |
| **Autopilot ON** | Trust=1 — mutations via `agent_loop` uniquement (`core/autopilot.py`) |

Détails : [`docs/TRUST-AND-SECURITY.md`](docs/TRUST-AND-SECURITY.md)

**Par module (code + alternatives)** : [`docs/presentation/trust_by_module.json`](docs/presentation/trust_by_module.json)

---

## 📖 Présentation & guides utilisateur

| Ressource | Description |
|-----------|-------------|
| [`docs/presentation/index.html`](docs/presentation/index.html) | Visuels + logique des 21 modules |
| [`docs/presentation/interfaces.html`](docs/presentation/interfaces.html) | Wireframes + tutoriels + Trust enrichi |
| [**PDF interfaces (32 p.)**](docs/presentation/exports/Gaia-Opal-Interfaces-21-modules.pdf) | Présentation entreprise A4 |
| [`docs/presentation/MODULES-UTILISATEUR.md`](docs/presentation/MODULES-UTILISATEUR.md) | Guide Markdown (Mermaid) |

**Bureau Windows** : `Creer-Bureau-Presentation.bat` — raccourcis + copie PDF sur le Bureau

```bat
Lancer-Presentation-Interfaces.bat    rem wireframes + tutoriels
Lancer-Presentation-Modules.bat       rem guide utilisateur
```

Régénérer HTML/PDF :

```bat
scripts\Build-Interfaces-HTML.bat
scripts\Export-Presentation-PDF-JPEG.bat
```

Données éditables : `docs/presentation/modules_tutorials.json` · `docs/presentation/trust_by_module.json`

---

## 🛠️ ToolRegistry

~**151 outils** auto-découverts au boot (`kernel/tool.py`). Inventaire : `REGISTRE.md`, `apps/tool_catalog.py`

---

## 🌐 Réseau · Courriel · Cluster

- **Réseau** : SIM / matériel réel / Forcer (Trust=0) — `apps/network/panel.py`
- **Courriel** : brouillons + SMTP · **Microsoft Graph** (OAuth v1.1.1 — boîte, lu/non-lu, reply/forward)
- **Cluster RJ45** : `10.0.0.1` ↔ `10.0.0.2` — scripts `Link-MiniPC.ps1`, etc.

Détails : [`docs/CONFIG.md`](docs/CONFIG.md), [`docs/OAUTH-V1.1.md`](docs/OAUTH-V1.1.md)

---

## 📂 Arborescence (résumé)

```text
Gaia-Supervisor/
├── gaia_opal.py          ★ UI native
├── os.py                 ★ Boot Gaia-OS
├── gaia_chat.py          ★ Chat Ga-ia + intents NL
├── apps/                 21 panneaux (registry.py)
├── ui/status_column.py   Colonne droite
├── kernel/               boot, ToolRegistry, node
├── core/                 autopilot, confirm_tokens, nl_intents
├── modules/              ~70 modules métier
├── docs/presentation/    Guides HTML, PDF, trust_by_module.json
├── installer/            MSI Inno Setup
└── build_opal.spec       → dist/Gaia-Opal/Gaia-Opal.exe
```

Données runtime : `{GAIA_BASE}/config/gaia.json` — voir [docs/CONFIG.md](docs/CONFIG.md)

---

## 🧪 Tests

```bat
Lancer-Benchmark.bat              rem boucle complète (review + bench + tests)
Lancer-Tests-GUI.bat              rem Windows + PyQt6 (21 panneaux)
Lancer-Checklist-V1.0.1.bat       rem validation terrain v1.0.1 / v1.1.1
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
| [docs/TRUST-AND-SECURITY.md](docs/TRUST-AND-SECURITY.md) | Trust=0, jetons, Autopilot |
| [docs/RELEASE-V1.1.1-DRAFT.md](docs/RELEASE-V1.1.1-DRAFT.md) | Gates tag v1.1.1-opal |
| [**docs/ROADMAP-UI-NOVICE-EXPERT.md**](docs/ROADMAP-UI-NOVICE-EXPERT.md) | **Feuille de route UI friendly (Novice / Expert)** |
| [CHANGELOG.md](CHANGELOG.md) | Historique des versions |
| [REVIEW-BOUCLE-latest.md](REVIEW-BOUCLE-latest.md) | Dernière relecture |

---

*Gaia-OS v1.1.1-opal (DRAFT) · 21 apps · ~151 outils · NL intents · UI française · native-first*
