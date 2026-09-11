# Démarrage — Gaia-OS / Gaia-Opal

## Prérequis

| Composant | Détail |
|-----------|--------|
| **OS** | **Windows 10/11** *et* **Linux / Omarchy** (même dépôt) |
| **Installateur Windows** | `Install-Gaia.bat` |
| **Python** | 3.11 ou 3.12 — venv |
| **PyQt6** | Interface native (`requirements.txt`) |
| **Ollama** | Optionnel pour le chat — défaut `http://127.0.0.1:11434` |

> **Windows (PC-Puissance) :** `Install-Gaia.bat` puis `Lancer-GaiaOpal.bat` (lanceurs **non exécutés** dans l’audit cloud Linux).  
> **Linux / Omarchy :** `python3 gaia_opal_run.py` ou `./scripts/launch-gaia-opal.sh`  
> Mini-PC Qdrant/RAG : `deploy/mini-pc/` — **non validé** ici.  
> Adressage / ports / bus : [RESEAU-ET-COMM.md](RESEAU-ET-COMM.md).

> **PYTHONPATH** : laisser vide. `bootstrap.py` et `core/env_guard.py` gèrent les chemins.

---

## Lancement utilisateur

### Mode simple (recommandé — famille)

**Windows :** `Lancer-GaiaOpal-Mode-Simple.bat`  
**Linux / Omarchy :** `GAIA_FORCE_UI_MODE=novice python3 gaia_opal_run.py`

- Chat Ga-ia en une fenêtre — **7 agents** spécialisés (chips en en-tête)
- **Centre d'intelligence** 🧠 — ajout, indexation, recherche locale
- Suggestions cliquables · caméra et micro (MediaBar)
- Guide : [GUIDE-NOVICE-MINIMAL.md](tuto/GUIDE-NOVICE-MINIMAL.md) · [HTML](tuto/guide-novice-minimal.html)

### Mode expert

**Windows :** `Lancer-GaiaOpal-Mode-Expert.bat`  
**Linux / Omarchy :** `GAIA_FORCE_UI_MODE=expert python3 gaia_opal_run.py`

Sidebar groupée · **34 apps** (`apps/registry.py`). Un chiffre « 24 modules » dans d’anciens tutos est obsolète.

### Équivalent générique

**Windows :** `Lancer-GaiaOpal.bat`  
**Linux :** `./scripts/launch-gaia-opal.sh`

L'installateur MSI (Windows) place `Gaia-Opal-<version>.exe` dans `Program Files\Gaia-Opal`. Pas d’équivalent MSI Linux.

Sur `main`, le README citait `Lancer-GaiaOpal-Avec-Ollama.bat` : **absent** de ce checkout — lancer `ollama serve` à part.

---

## Quel guide lire ?

Table reprise de `main`. Les PDF **ne sont pas** dans ce checkout ; les générer localement si besoin.

| Besoin | Document | PDF |
|--------|----------|-----|
| Interface minimaliste (débutant) | [GUIDE-NOVICE-MINIMAL.md](tuto/GUIDE-NOVICE-MINIMAL.md) | — |
| Agents spécialisés (7) | [AGENTS-SPECIALISES.md](AGENTS-SPECIALISES.md) | — |
| Centre d'intelligence | [KNOWLEDGE.md](KNOWLEDGE.md) | — |
| Les **34** apps (pas « 24 modules ») | [APPS.md](APPS.md) | [Ergonomie](presentation/exports/Gaia-Opal-Presentation-Ergonomie.pdf) |
| Réseau / IPs / bus | [RESEAU-ET-COMM.md](RESEAU-ET-COMM.md) | — |
| Tutoriel pas à pas illustré | [TUTO-FONCTIONNEMENT.md](tuto/TUTO-FONCTIONNEMENT.md) | [Tuto fonctionnement](presentation/exports/Gaia-Opal-Tuto-Fonctionnement.pdf) |
| Premiers pas mode simple | [MODE-NOVICE.md](tuto/MODE-NOVICE.md) | [Modes novice/expert](presentation/exports/Gaia-Opal-Modes-Novice-Expert.pdf) |
| Ambiances & compagnon vivant | [COMPAGNON-VIVANT.md](COMPAGNON-VIVANT.md) | [Guide famille](presentation/exports/Gaia-Opal-Presentation-Famille.pdf) |

Windows (chemins réels du dépôt, pas la racine citée sur `main`) :

```bat
scripts\launchers\setup\creer-presentation-ergonomie.bat
scripts\launchers\setup\creer-tuto-fonctionnement.bat
```

---

## Lancement développeur

**Linux / Omarchy :**

```bash
export GAIA_BASE="$(pwd)"
python3 gaia_opal_run.py
```

**Windows :**

```bat
cd Gaia-Supervisor
set GAIA_BASE=%CD%
Lancer-GaiaOpal.bat
```

---

## Séquence de boot

```
Windows : Lancer-GaiaOpal.bat  |  Linux : scripts/launch-gaia-opal.sh
  → GAIA_BASE = racine du dépôt (ou $HOME/Gaia)
  → os.py native
      → kernel.boot_os()
      → GaiaOpalWindow (PyQt6)
          → ui_mode = novice → NoviceHome (chat)
          → ui_mode = expert → ExpertSidebar + CenterStage (34 apps)
```

---

## Réseau local (templates, pas un LAN mesuré)

Détail : [RESEAU-ET-COMM.md](RESEAU-ET-COMM.md).

- **PC-Puissance** Windows `10.0.0.1` (`installer/config/gaia.windows.json`) ↔ **Mini-PC cluster** Omarchy `10.0.0.2` (`config/gaia.minipc.json`), politique `link_policy: rj45_only` (`gaia_common.cfg`).
- **`gaia.omarchy.json`** = nœud **isolé**, **sans IP** — ce n’est pas le Mini-PC cluster.
- Gaia-Opal = **PyQt6** (pas d’UI HTTP). Port **8080** = `gaia-rust-core`. API Python = **8001** opt-in (`GAIA_ALLOW_WEB=1`).
- Mesh kernel = UDP `224.0.0.150:15050`. Clés JSON `transport_port=8701` ≠ ce bind.

Un seul PC : `Lancer-GaiaOpal-Standalone.bat` / `scripts/launch-gaia-opal-standalone.sh` (`GAIA_STANDALONE=1`).

---

## Interface — deux expériences

### Mode simple

| Zone | Rôle |
|------|------|
| **En-tête** | Ga-ia · Mode autonome · Mode expert |
| **Ambiances** | Barre scrollable — change les suggestions |
| **Accès rapide** | 5 groupes → module expert |
| **Chat** | Bulles Vous / Réflexion / Ga-ia |
| **Média** | Caméra + micro |

### Mode expert (3 colonnes)

| Colonne | Contenu |
|---------|---------|
| **Gauche** (`ui/expert_sidebar.py`, 284 px) | Accès rapide (Chat, Agenda, Fichiers, Réseau) · filtre modules · 5 groupes repliables · badge Autopilot · 8 thèmes |
| **Centre** (`ui/center_stage.py`) | Fil d'Ariane `Gaia · Groupe` · titre module · panneau actif — vue simple ou complète |
| **Droite** (`ui/status_column.py`) | CPU, cluster, Wi‑Fi/BT, état live |

---

## Ergonomie des modules

Variable `GAIA_SIMPLE_UI=1` (défaut) : gros boutons, résultat en français, JSON repliable.

| Tier | Exemples |
|------|----------|
| 🟢 Quotidien | Chat, Agenda, Fichiers, Voix |
| 🎨 Créer | Rêves, 3D |
| 📬 Communication | Courriel, Réseau (confirmation Trust) |
| 🏠 Maison | Domotique, Sense, Vision |
| 🚀 Avancé | Autopilot, Skills, Fleet |
| 🔧 Technique | Terminal, Santé, GitHub |

Référence code : `core/module_ergonomics.py` · PDF : `Gaia-Opal-Presentation-Ergonomie.pdf`

---

## Données et configuration

Toutes les données vivent sous **`GAIA_BASE`** (voir [CONFIG.md](CONFIG.md)) :

```text
{GAIA_BASE}/
├── config/gaia.json       # config unique (ui_mode, oauth, etc.)
├── config/email.json      # identifiants chiffrés (optionnel)
├── state/network_sim.json
├── faces/, models/, memory/, logs/, agenda/
```

---

## Tests

Windows (cités sur `main` ; `Lancer-Tests-GUI.bat` / `Lancer-Phase-Correction.bat` **absents** de ce checkout) :

```bat
pytest tests/test_module_ergonomics.py -v
```

Les deux OS (headless) :

```bash
QT_QPA_PLATFORM=offscreen GAIA_SIM=1 GAIA_TEST_MODE=1 \
  python -m pytest tests/ -q -m "not slow and not network"
```

Skip forcé : `GAIA_SKIP_GUI_TESTS=1`

---

## Suite

- [ARCHITECTURE.md](ARCHITECTURE.md) — couches système
- [APPS.md](APPS.md) — les **34** applications
- [ENTRYPOINTS.md](ENTRYPOINTS.md) — lanceurs Windows et Linux
- [tuto/TUTO-FONCTIONNEMENT.md](tuto/TUTO-FONCTIONNEMENT.md) — tutoriel illustré v1.2
- [COMPAGNON-VIVANT.md](COMPAGNON-VIVANT.md) — ambiances compagnon vivant
