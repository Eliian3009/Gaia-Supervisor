# ▌GAIA-OS / Gaia-Opal — v1.2.0-opal

**Gaia-OS** est le noyau local (kernel, services, ToolRegistry). **Gaia-Opal** est l'interface bureau native — compagnon IA **offline**, **Trust=0**, **100 % français**, **sans page web** par défaut.

> **Version dev :** `v1.2.0-opal` (UI friendly livrée — tag après validation terrain)  
> **Noyau :** roadmap 100 volumes — **30/100 faits** (voir [FEUILLE-DE-ROUTE.md](docs/roadmap/FEUILLE-DE-ROUTE.md))  
> **EXE :** `Gaia-Opal-<version>.exe` (ex. `Gaia-Opal-1.2.0-opal.exe`) · **Entry UI :** `gaia_opal.py`  
> **Doc complète :** [`docs/README.md`](docs/README.md) · **Statut :** [`ETAT-PROJET.md`](ETAT-PROJET.md)

---

## ✨ Principes

| Principe | Détail |
|----------|--------|
| **Offline-first** | Modèles et données sous `GAIA_BASE` — aucun cloud obligatoire |
| **Trust=0** | Aucune action réseau/mail/deploy sans confirmation humaine ou Autopilot explicite |
| **Deux modes** | **Simple** (chat Ga-ia) · **Expert** (21 modules groupés) |
| **Ergonomie** | Actions en 1–2 clics · résultat en français · JSON repliable (`GAIA_SIMPLE_UI=1`) |
| **Thème UI** | **Orange Rouille** par défaut — texture cuivre homogène, cartes verre |
| **Compagnon vivant** | 11 ambiances — suggestions adaptées au style d'usage |
| **Langage courant** | Chat NL → outils via `core/nl_intents.py` (21 modules) |
| **Robustesse** | Mode SIM auto si matériel absent |
| **Langue** | Interface 100 % française |

---

## 🎨 Interface — Orange Rouille

Thème par défaut **Wasteland** : grain cuivre brossé, colonnes et cartes en verre, une texture continue sur toute la fenêtre.

| Capture | Description |
|---------|-------------|
| ![Mode simple](docs/tuto/screenshots/01-fenetre-mode-simple.png) | Mode simple — chat + média |
| ![Mode expert](docs/tuto/screenshots/04-fenetre-mode-expert.png) | Mode expert — 3 colonnes |

| Ressource | Lien |
|-----------|------|
| **Galerie thème** | [`docs/tuto/wasteland-premium.html`](docs/tuto/wasteland-premium.html) |
| **Captures tutoriel** | [`docs/tuto/screenshots/`](docs/tuto/screenshots/) |
| **21 modules** | [`docs/validation/screenshots/index.html`](docs/validation/screenshots/index.html) |
| **Tokens UI** | [`ui/themes.py`](ui/themes.py) · [`ui/card_styles.py`](ui/card_styles.py) |

```bat
python scripts\capture_tuto_screenshots.py
python scripts\capture_all_modules_screenshots.py
```

---

## 🧊 Mode simple — recommandé (famille)

```
┌────────────────────────────────────────────┬──────────────────┐
│  Ga-ia · Ambiances · Accès rapide (5 grp)  │  Caméra · Micro  │
│  Chat (bulles Vous / Réflexion / Ga-ia)    │  (panneau média) │
│  Suggestions cliquables                    │                  │
└────────────────────────────────────────────┴──────────────────┘
```

```bat
Lancer-GaiaOpal-Mode-Simple.bat
```

- **Ambiances** : Romance · Créatif · Productif · Maison… → [`docs/COMPAGNON-VIVANT.md`](docs/COMPAGNON-VIVANT.md)
- **Accès rapide** : 5 groupes ouvrent un module en mode expert en un clic
- **Autopilot** : case « Mode autonome » dans l'en-tête (activation consciente)

---

## ⚙ Mode expert — 21 modules · 5 groupes

```
┌──────────────────┬──────────────────────────────┬──────────────────┐
│ GAUCHE (284 px)  │         CENTRE               │     DROITE       │
│ ExpertSidebar    │   CenterStage                │  status_column   │
│ · accès rapide   │   fil d'Ariane Gaia · Groupe │  CPU · réseau ·  │
│ · filtre modules │   titre module + apps/panel  │  cluster · USB   │
│ · 5 groupes      │   vue simple ou complète     │  état live       │
│ · 8 thèmes       │                              │                  │
└──────────────────┴──────────────────────────────┴──────────────────┘
```

```bat
Lancer-GaiaOpal-Mode-Expert.bat
```

| Groupe | Modules |
|--------|---------|
| 💬 Parler & Créer | Chat, Rêves, 3D, Voix |
| 📅 Quotidien | Agenda, Courriel, Fichiers, Réseau |
| 🏠 Environnement | Maison, Sense, World, Vision |
| 🚀 Agent & Ops | Autopilot, Skills, Fleet, Deploy |
| 🔧 Technique | Terminal, Code Graph, Santé, GitHub |

**Comparaison ergonomique** (tier, complexité, actions simples) : [`core/module_ergonomics.py`](core/module_ergonomics.py)

---

## 🚀 Démarrage (Windows)

| Utilisateur | Développeur |
|-------------|-------------|
| **`Install-Gaia.bat`** — installateur complet | `pip install -r requirements.txt` |
| `Lancer-GaiaOpal-Mode-Simple.bat` | `set GAIA_BASE=%CD%` puis `python gaia_opal.py` |
| `Lancer-GaiaOpal.bat` (même défaut) | `python os.py native` |
| `Gaia-Opal-Setup-<version>.exe` (MSI) | `installer\Build-Installer.ps1` |
| `Lancer-GaiaOpal-Avec-Ollama.bat` | `Lancer-Tests-GUI.bat` (tests PyQt6) |

**Boot :** `bootstrap` → `error_log` → réseau (SIM auto) → `kernel.boot_os()` → PyQt6

> Web legacy : `set GAIA_ALLOW_WEB=1` puis `python supervisor.py` — [docs/LEGACY.md](docs/LEGACY.md)

### Prérequis

**Installation automatique :** `Install-Gaia.bat` installe Python 3.11, PyQt6, Ollama, FFmpeg et configure `GAIA_BASE`.

| Composant | Détail |
|-----------|--------|
| Python 3.11 | Mode dev — inclus dans `Gaia-Opal-<version>.exe` (MSI) |
| PyQt6 + deps | `requirements.txt` |
| Ollama | LLM local — `nemotron-nano:9b` |
| FFmpeg 8.1.2 | Caméra / vision (portable) |

> Guide complet : [`installer/README-INSTALLATION.md`](installer/README-INSTALLATION.md)

---

## 📱 21 applications

Registre : `apps/registry.py` — liste complète : [`docs/APPS.md`](docs/APPS.md)

cube · chat · autopilot · skills · codegraph · deploy · sense · world · fleet · files · terminal · agenda · **network** · **mail** · studio3d · dreams · health · github · vision · voice · home

### Niveaux d'usage (ergonomie)

| Tier | Exemples | Usage |
|------|----------|-------|
| 🟢 **Quotidien** | Chat, Agenda, Fichiers, Voix, World | Chat ou 1–2 clics |
| 🎨 **Créer** | Rêves, 3D | Créativité — 2–3 clics |
| 📬 **Communication** | Courriel, Réseau | Confirmation Trust requise |
| 🏠 **Maison** | Domotique, Sense, Vision | Environnement & capteurs |
| 🚀 **Avancé** | Autopilot, Skills, Fleet, Deploy | Autopilot recommandé |
| 🔧 **Technique** | Terminal, Code Graph, Santé, GitHub | IT / développeurs |

### Chat en langage courant

Phrases du type *« scan wifi »*, *« ouvre le courriel »*, *« montre mon agenda »* sont routées vers les outils correspondants :

- Routeur : [`core/nl_intents.py`](core/nl_intents.py)
- Intégration chat : [`gaia_chat.py`](gaia_chat.py)
- Autopilot : [`modules/agent_loop.py`](modules/agent_loop.py)

---

## 🔒 Trust & sécurité

| Mode | Comportement |
|------|--------------|
| **Trust=0** (défaut) | Chat, Terminal et UI interactifs — pas de mutation silencieuse |
| **confirm_token** | Mail, réseau (forcer) — `QMessageBox` + jeton HMAC |
| **Autopilot ON** | Trust=1 — mutations via `agent_loop` uniquement |

Détails : [`docs/TRUST-AND-SECURITY.md`](docs/TRUST-AND-SECURITY.md) · [`docs/presentation/trust_by_module.json`](docs/presentation/trust_by_module.json)

---

## 📖 Présentations & guides (PDF)

| PDF | Pages | Contenu |
|-----|-------|---------|
| [**Ergonomie**](docs/presentation/exports/Gaia-Opal-Presentation-Ergonomie.pdf) | **15** | **Matrice 21 modules · fiches par tier · screenshots** |
| [**Tuto fonctionnement**](docs/presentation/exports/Gaia-Opal-Tuto-Fonctionnement.pdf) | **32** | Mode simple, ambiances, 21 modules illustrés |
| [**Guide famille**](docs/presentation/exports/Gaia-Opal-Presentation-Famille.pdf) | 29 | Compagnon vivant, démo, limites réelles |
| [**Guide entreprise**](docs/presentation/exports/Gaia-Opal-Presentation-Entreprise.pdf) | 30 | Trust, ops, 21 modules métier |
| [**Modes novice/expert**](docs/presentation/exports/Gaia-Opal-Modes-Novice-Expert.pdf) | 6 | Bascule simple ↔ expert |
| [**Interfaces**](docs/presentation/exports/Gaia-Opal-Interfaces-21-modules.pdf) | 32 | Wireframes + tutoriels + Trust code |

### Générer en un clic

```bat
Creer-Presentation-Ergonomie.bat      REM PDF comparaison ergonomique
Creer-Tuto-Fonctionnement.bat         REM tutoriel illustré complet
Creer-Bureau-Presentation.bat         REM raccourcis + copies Bureau
```

### Guides Markdown / HTML

| Ressource | Description |
|-----------|-------------|
| [`docs/tuto/TUTO-FONCTIONNEMENT.md`](docs/tuto/TUTO-FONCTIONNEMENT.md) | Tutoriel illustré v1.2 (source) |
| [`docs/tuto/MODE-NOVICE.md`](docs/tuto/MODE-NOVICE.md) | Pas à pas mode simple & expert |
| [**Galerie Orange Rouille**](tuto/wasteland-premium.html) | **Captures thème Wasteland homogène** |
| [`docs/tuto/screenshots/`](tuto/screenshots/) | Screenshots tutoriel (01–06) |
| [`docs/COMPAGNON-VIVANT.md`](docs/COMPAGNON-VIVANT.md) | Ambiances compagnon vivant |
| [`docs/presentation/MODULES-UTILISATEUR.md`](docs/presentation/MODULES-UTILISATEUR.md) | Guide par module (Mermaid) |
| [`docs/presentation/index.html`](docs/presentation/index.html) | Présentation navigateur |
| [`docs/validation/screenshots/`](docs/validation/screenshots/index.html) | Galerie captures 21 modules |

---

## 🧠 Noyau Gaia-Supervisor — roadmap 100 volumes (30/100)

Le noyau est construit par paliers de 10 volumes (spec dans `docs/roadmap/volet-XX-*.md`).

| Palier | Thème | Vols | Statut |
|:------:|:------|:----:|:------:|
| I | Fondations & Kernel | 1–10 | ✅ FAIT |
| II | Orchestration Multi-Agent | 11–20 | ✅ FAIT |
| III | LLM & Inférence | 21–30 | ✅ FAIT |
| IV | UI/UX Gaia-Opal | 31–40 | 🔄 EN COURS (2/10) |
| V | Sécurité & Hardening | 41–50 | ⏳ |
| VI | Unreal Engine & 3D | 51–60 | ⏳ |
| VII | Vision & Capture | 61–70 | ⏳ |
| VIII | Outils & Intégrations | 71–80 | ⏳ |
| IX | Déploiement & Distribution | 81–90 | ⏳ |
| X | Qualité, Tests & Observabilité | 91–100 | ⏳ |

**Piliers livrés :** boot robuste · config unique (`gc`) · bus IPC + NodeRegistry 2 nœuds · supervision services · orchestration multi-agent (Supervisor, Handoff, GroupChat, A2A, ORA, survie) · LLM (pool modèles, fallback OpenRouter, streaming, cache sémantique, éval, LoRA, observabilité).

**Suivi :** [`docs/roadmap/FEUILLE-DE-ROUTE.md`](docs/roadmap/FEUILLE-DE-ROUTE.md) (détail par volume) · [`docs/roadmap/HISTORIQUE.md`](docs/roadmap/HISTORIQUE.md) (journal des faits)

---

## 🔀 Pipelines disponibles — les différentes voies

Plusieurs pipelines peuvent exécuter la même capacité. Chaque voie est **configurable** via `gaia.json` (jamais en dur).

### 1. Pipelines LLM (inférence)

| Pipeline | Rôle | Activation | Statut |
|:---------|:-----|:-----------|:------:|
| **Ollama local** (défaut) | `huihui-4:8b` sur 4070 Ti — offline-first | `ollama_base` (défaut) | ✅ actif |
| **Fallback OpenRouter** | bascule auto → `nemotron-3-nano` si Ollama KO | `openrouter_key` présente | ✅ actif |
| **Streaming SSE** | 1er token < 1,5 s, annulation propre | `stream=True` (param) | ✅ actif |
| **Cache sémantique** | réponses similaires servies sans re-calcul | `cache_ttl` / `cache_similarity` | ✅ actif |
| **RAG Gaia** | docs projet → réponses sourcées (BM25/embeddings) | `rag_docs` (gc.path) | ✅ actif |
| **VLM gemma4** | analyse d'images sur le nœud Puissance | `vision` (V66) | ⏳ roadmap |
| **LiteLLM / DSPy / Qdrant / LocalAI** | pipelines optionnels (squelettes livrés, désactivés) | flags `*_enabled` — voir [`docs/V2-LLM-PIPELINES.md`](docs/V2-LLM-PIPELINES.md) | ⚪ opt-in |

### 2. Pipelines de lancement (UI)

| Voie | Comment | Quand |
|:-----|:--------|:------|
| **Double-clic .lnk bureau** | `Gaia-Opal.lnk` → `.bat` → `gaia_opal_run.py` (re-exec venv) | usage quotidien (recommandé) |
| **EXE frozen** | `build_opal.spec` → `dist/Gaia-Opal-<version>.exe` (PyInstaller one-file) | livrable portable |
| **Mode simple / expert** | `.bat` dédiés (`Lancer-GaiaOpal-Mode-Simple/Expert.bat`) | profils d'usage |
| **API FastAPI** | `supervisor.py` opt-in → endpoints `/api/*` + Swagger | intégration distante |

### 3. Pipelines de déploiement

| Voie | Rôle | Statut |
|:-----|:-----|:------:|
| **PyInstaller EXE** | one-file portable (Device Guard bloque non signés → fallback .bat) | ✅ existant |
| **.bat / .lnk** | launcher de référence, re-exec venv D:\Gaia\.venv | ✅ existant |
| **Distribution RJ45** | sync Mini-PC ↔ Puissance via `Link-MiniPC.ps1` | ⏳ V85 |
| **Docker** | évaluation (RAG/API/workers, pas la UI) | ⏳ V86 |
| **Updater / rollback** | MAJ auto + retour arrière | ⏳ V84/V89 |

### Règle transversale
Toutes les voies convergent vers le **même noyau** (`kernel/`) : une capacité implémentée une fois est disponible partout (UI, EXE, API, agents). Les différences ne sont que des **transports**.

---

## 🛠️ ToolRegistry

**268 outils actionnables** (auto-découverts ; +61 symboles stdlib captés par introspection) (`kernel/tool.py`). Inventaire : `REGISTRE.md`, `apps/tool_catalog.py`

---

## 🌐 Réseau · Courriel · Cluster

- **Réseau** : SIM / matériel réel / Forcer (Trust=0) — `apps/network/panel.py`
- **Courriel** : brouillons + SMTP · **Microsoft Graph** (OAuth v1.1.1)
- **Cluster RJ45** : `10.0.0.1` ↔ `10.0.0.2`

Détails : [`docs/CONFIG.md`](docs/CONFIG.md), [`docs/OAUTH-V1.1.md`](docs/OAUTH-V1.1.md)

---

## 📂 Arborescence (résumé)

```text
Gaia-Supervisor/
├── gaia_opal.py              ★ UI native (modes simple/expert)
├── ui/novice_home.py         ★ Mode simple — chat + ambiances
├── core/module_ergonomics.py ★ Comparaison 21 modules
├── core/companion_vibes.py   ★ Ambiances compagnon vivant
├── apps/                     21 panneaux (vue simple GAIA_SIMPLE_UI)
├── docs/presentation/        Guides HTML + PDF exports
├── docs/tuto/                Tutoriels illustrés + screenshots
└── build_opal.spec           → dist/Gaia-Opal-<version>/Gaia-Opal-<version>.exe
```

---

## 🧪 Tests

```bat
Lancer-Tests-GUI.bat              rem 21 panneaux PyQt6
Lancer-Phase-Correction.bat       rem validation phases + modules
Lancer-Benchmark.bat              rem boucle complète
pytest tests/test_module_ergonomics.py
```

---

## 📚 Documentation

| Document | Contenu |
|----------|---------|
| [**docs/README.md**](docs/README.md) | Index documentation |
| [docs/roadmap/FEUILLE-DE-ROUTE.md](docs/roadmap/FEUILLE-DE-ROUTE.md) | **Roadmap détaillée 100 volumes (30/100)** |
| [docs/roadmap/HISTORIQUE.md](docs/roadmap/HISTORIQUE.md) | Journal continu de progression |
| [docs/V2-LLM-PIPELINES.md](docs/V2-LLM-PIPELINES.md) | Pipelines LLM optionnels (LiteLLM/DSPy/Qdrant/LocalAI) |
| [docs/GETTING-STARTED.md](docs/GETTING-STARTED.md) | Installation et lancement |
| [docs/ROADMAP-UI-NOVICE-EXPERT.md](docs/ROADMAP-UI-NOVICE-EXPERT.md) | Feuille de route UI v1.2 |
| [docs/PHASES-CORRECTION-LIMITES.md](docs/PHASES-CORRECTION-LIMITES.md) | Plan correction limites |
| [CHANGELOG.md](CHANGELOG.md) | Historique des versions |

---

*Gaia-OS v1.2.0-opal · 21 apps · mode simple + expert · ergonomie · compagnon vivant · offline-first*
