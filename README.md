# ▌GAIA-OS / Gaia-Opal — v1.2.0-opal

**Gaia-OS** est le noyau local (kernel, services, ToolRegistry). **Gaia-Opal** est l'interface bureau native — compagnon IA **offline**, **Trust=0**, **100 % français**, **sans page web** par défaut.

> **Version dev :** `v1.2.0-opal` (UI friendly livrée — tag après validation terrain)  
> **EXE :** `Gaia-Opal-<version>.exe` (ex. `Gaia-Opal-1.2.0-opal.exe`) · **Entry UI :** `gaia_opal.py`  
> **Doc complète :** [`docs/README.md`](docs/README.md) · **Statut :** [`ETAT-PROJET.md`](ETAT-PROJET.md)

---

## ✨ Principes

| Principe | Détail |
|----------|--------|
| **Offline-first** | Modèles et données sous `GAIA_BASE` — aucun cloud obligatoire |
| **Trust=0** | Aucune action réseau/mail/deploy sans confirmation humaine ou Autopilot explicite |
| **Deux modes** | **Simple** (chat Ga-ia + 7 agents + savoir 🧠) · **Expert** (24 modules groupés) |
| **Ergonomie** | Actions en 1–2 clics · résultat en français · JSON repliable (`GAIA_SIMPLE_UI=1`) |
| **Thème UI** | **Gaia Minimal** par défaut — sombre cuivre ; 9 thèmes cyclables en expert |
| **Agents** | 7 spécialistes (Savoir, Création, Système, Vision, Quotidien, Ops) — routage auto |
| **Langage courant** | Chat NL → outils via `core/nl_intents.py` (24 modules) |
| **Robustesse** | Mode SIM auto si matériel absent |
| **Langue** | Interface 100 % française |

---

## 🎨 Interface — Gaia Minimal (défaut)

Thème **Gaia Minimal** : fond sombre, accents cuivre, interface chat-first. **Orange Rouille** et 7 autres thèmes restent disponibles en mode expert.

| Ressource | Lien |
|-----------|------|
| **Guide novice (nouveau)** | [`docs/tuto/guide-novice-minimal.html`](docs/tuto/guide-novice-minimal.html) |
| **7 agents spécialisés** | [`docs/AGENTS-SPECIALISES.md`](docs/AGENTS-SPECIALISES.md) |
| **Centre d'intelligence** | [`docs/KNOWLEDGE.md`](docs/KNOWLEDGE.md) |
| **24 modules** | [`docs/APPS.md`](docs/APPS.md) |
| **Captures minimal UI** | [`docs/validation/screenshots/minimal-ui/`](docs/validation/screenshots/minimal-ui/) |
| **Galerie Orange Rouille** | [`docs/tuto/wasteland-premium.html`](docs/tuto/wasteland-premium.html) |
| **Tokens UI** | [`ui/themes.py`](ui/themes.py) · [`ui/minimal_qss.py`](ui/minimal_qss.py) |

```bat
python scripts\capture_minimal_ui.py
python scripts\capture_all_modules_screenshots.py
```

---

## 🧊 Mode simple — recommandé (famille)

```
┌──────────────────────────────────────────────────────────────────┐
│  Ga-ia  [✨🧠🎨⚙👁📅🚀]  🧠 Savoir  Auto ☐  Expert              │
│  Chat · bulles Vous / Ga-ia / Action / Savoir                    │
│  [Suggestions] · champ NL · →                                    │
│  [Caméra · Micro]                                                │
└──────────────────────────────────────────────────────────────────┘
```

```bat
Lancer-GaiaOpal-Mode-Simple.bat
```

- **7 agents** : Savoir, Création, Système, Vision, Quotidien, Ops — ou routage **auto** ✨
- **Centre d'intelligence 🧠** : ajouter, indexer, chercher dans le savoir local
- **Suggestions** : wifi, agenda, savoir, diagnostic…
- **Autopilot** : toggle **Auto** dans l'en-tête (activation consciente)
- **Tutoriel complet** : [`docs/tuto/GUIDE-NOVICE-MINIMAL.md`](docs/tuto/GUIDE-NOVICE-MINIMAL.md)

---

## ⚙ Mode expert — 24 modules · 5 groupes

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
| 💬 Parler & Créer | Chat, Rêves, 3D, Voix, **Images** |
| 📅 Quotidien | Agenda, Courriel, Fichiers, **Savoir**, Réseau |
| 🏠 Environnement | Maison, Sense, World, Vision |
| 🚀 Agent & Ops | Autopilot, Skills, Fleet, Deploy |
| 🔧 Technique | Terminal, Code Graph, Santé, GitHub, **Unreal** |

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

## 🎓 Formation développeur (gratuite, en français)

Parcours ultra-complet : **Python · Git · projets · conception de systèmes** (CS50P, freeCodeCamp, 7 annexes, programme 12 mois).

| Ouvrir | Lien |
|--------|------|
| **Accueil HTML** | [`docs/formation/index.html`](docs/formation/index.html) |
| **Parcours complet** | [`docs/formation/parcours-developpeur-complet.html`](docs/formation/parcours-developpeur-complet.html) |
| **PDF (28 pages)** | [`docs/formation/exports/Gaia-Formation-Developpeur-Complet.pdf`](docs/formation/exports/Gaia-Formation-Developpeur-Complet.pdf) |

### Aperçu en ligne (sans installation)

- [Accueil formation](https://htmlpreview.github.io/?https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/main/docs/formation/index.html)
- [Parcours complet](https://htmlpreview.github.io/?https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/main/docs/formation/parcours-developpeur-complet.html)

### Sur votre machine

```bat
start docs\formation\index.html
```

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

## 🛠️ ToolRegistry

~**151 outils** auto-découverts au boot (`kernel/tool.py`). Inventaire : `REGISTRE.md`, `apps/tool_catalog.py`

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
| [docs/GETTING-STARTED.md](docs/GETTING-STARTED.md) | Installation et lancement |
| [docs/ROADMAP-UI-NOVICE-EXPERT.md](docs/ROADMAP-UI-NOVICE-EXPERT.md) | Feuille de route UI v1.2 |
| [docs/PHASES-CORRECTION-LIMITES.md](docs/PHASES-CORRECTION-LIMITES.md) | Plan correction limites |
| [CHANGELOG.md](CHANGELOG.md) | Historique des versions |

---

*Gaia-OS v1.2.0-opal · 21 apps · mode simple + expert · ergonomie · compagnon vivant · offline-first*
