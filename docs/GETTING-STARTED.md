# Démarrage — Gaia-OS / Gaia-Opal

## Prérequis (Windows)

| Composant | Détail |
|-----------|--------|
| **OS** | Windows 10/11 (cible principale) |
| **Installateur** | `Install-Gaia.bat` — installe tout automatiquement |
| **Python** | 3.11 — venv (mode dev) ou inclus dans `Gaia-Opal-<version>.exe` (MSI) |
| **PyQt6** | Interface native (`requirements.txt`) |
| **Ollama** | Local `http://127.0.0.1:11434` — installé par l'installateur |
| **FFmpeg** | Vision / caméra — téléchargé automatiquement |

> **Installation en une commande :** `Install-Gaia.bat`  
> **MSI complet :** voir [`installer/README-INSTALLATION.md`](../installer/README-INSTALLATION.md)

> **PYTHONPATH** : laisser vide. `bootstrap.py` et `core/env_guard.py` gèrent les chemins.

---

## Lancement utilisateur

### Mode simple (recommandé — famille)

```bat
Lancer-GaiaOpal-Mode-Simple.bat
```

- Chat Ga-ia en une fenêtre — **7 agents** spécialisés (chips en en-tête)
- **Centre d'intelligence** 🧠 — ajout, indexation, recherche locale
- Suggestions cliquables · caméra et micro (MediaBar)
- Guide : [GUIDE-NOVICE-MINIMAL.md](tuto/GUIDE-NOVICE-MINIMAL.md) · [HTML](tuto/guide-novice-minimal.html)

### Mode expert (24 modules)

```bat
Lancer-GaiaOpal-Mode-Expert.bat
```

Sidebar avec 5 groupes · panneaux simplifiés (`GAIA_SIMPLE_UI=1` par défaut).

### Équivalent générique

```bat
Lancer-GaiaOpal.bat
```

L'installateur MSI place `Gaia-Opal-<version>.exe` dans `Program Files\Gaia-Opal`.

---

## Quel guide lire ?

| Besoin | Document | PDF |
|--------|----------|-----|
| Interface minimaliste (débutant) | [GUIDE-NOVICE-MINIMAL.md](tuto/GUIDE-NOVICE-MINIMAL.md) | — |
| Agents spécialisés (7) | [AGENTS-SPECIALISES.md](AGENTS-SPECIALISES.md) | — |
| Centre d'intelligence | [KNOWLEDGE.md](KNOWLEDGE.md) | — |
| Comprendre les 24 modules | [APPS.md](APPS.md) | [Ergonomie](presentation/exports/Gaia-Opal-Presentation-Ergonomie.pdf) |
| Tutoriel pas à pas illustré | [TUTO-FONCTIONNEMENT.md](tuto/TUTO-FONCTIONNEMENT.md) | [Tuto fonctionnement](presentation/exports/Gaia-Opal-Tuto-Fonctionnement.pdf) |
| Premiers pas mode simple (legacy) | [MODE-NOVICE.md](tuto/MODE-NOVICE.md) | [Modes novice/expert](presentation/exports/Gaia-Opal-Modes-Novice-Expert.pdf) |
| Ambiances & compagnon vivant | [COMPAGNON-VIVANT.md](COMPAGNON-VIVANT.md) | [Guide famille](presentation/exports/Gaia-Opal-Presentation-Famille.pdf) |

Générer les PDF localement :

```bat
Creer-Presentation-Ergonomie.bat
Creer-Tuto-Fonctionnement.bat
```

---

## Lancement développeur

```bat
cd Gaia-Supervisor
set GAIA_BASE=%CD%
python gaia_opal.py
```

Avec Ollama préchauffé : `Lancer-GaiaOpal-Avec-Ollama.bat`

---

## Séquence de boot

```
Lancer-GaiaOpal.bat
  → GAIA_BASE = racine du dépôt
  → os.py native
      → kernel.boot_os()
      → GaiaOpalWindow (PyQt6)
          → ui_mode = novice → NoviceHome (chat)
          → ui_mode = expert → ExpertSidebar + CenterStage (21 modules)
```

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

```bat
Lancer-Tests-GUI.bat
Lancer-Phase-Correction.bat
pytest tests/test_module_ergonomics.py -v
```

Skip forcé : `set GAIA_SKIP_GUI_TESTS=1`

---

## Suite

- [ARCHITECTURE.md](ARCHITECTURE.md) — couches système
- [APPS.md](APPS.md) — les 21 applications
- [tuto/TUTO-FONCTIONNEMENT.md](tuto/TUTO-FONCTIONNEMENT.md) — tutoriel illustré v1.2
- [COMPAGNON-VIVANT.md](COMPAGNON-VIVANT.md) — ambiances compagnon vivant
