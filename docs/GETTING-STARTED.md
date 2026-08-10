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

---

## Lancement utilisateur

### Mode simple (recommandé — famille)

```bat
Lancer-GaiaOpal-Mode-Simple.bat
```

- **Un seul écran** : chat Ga-ia + 7 agents + centre d'intelligence 🧠
- **Suggestions** cliquables (wifi, agenda, savoir, diagnostic…)
- **Caméra et micro** en bas de fenêtre
- **Pas besoin** de choisir parmi 24 apps — parlez naturellement

### Mode expert (24 modules)

```bat
Lancer-GaiaOpal-Mode-Expert.bat
```

Sidebar avec 5 groupes · panneaux simplifiés (`GAIA_SIMPLE_UI=1` par défaut).

### Équivalent générique

```bat
Lancer-GaiaOpal.bat
```

---

## Quel guide lire ?

| Besoin | Document |
|--------|----------|
| **Première utilisation — tutoriel complet** | [**GUIDE-NOVICE-MINIMAL.md**](tuto/GUIDE-NOVICE-MINIMAL.md) |
| Comprendre les 7 agents | [AGENTS-SPECIALISES.md](AGENTS-SPECIALISES.md) |
| Centre d'intelligence (savoir) | [KNOWLEDGE.md](KNOWLEDGE.md) |
| Liste des 24 modules | [APPS.md](APPS.md) |
| Pas à pas illustré (complément) | [MODE-NOVICE.md](tuto/MODE-NOVICE.md) |
| Sécurité Trust=0 | [TRUST-AND-SECURITY.md](TRUST-AND-SECURITY.md) |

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
          → ui_mode = novice → GaiaMinimalShell (chat minimal)
          → ui_mode = expert → ExpertSidebar + CenterStage (24 modules)
```

---

## Interface — deux expériences

### Mode simple (`GaiaMinimalShell`)

| Zone | Rôle |
|------|------|
| **En-tête** | Ga-ia · **7 agents** (chips) · 🧠 Savoir · **Auto** · **Expert** |
| **Chat** | Bulles Vous / Ga-ia / Action / Savoir / Erreur |
| **Suggestions** | Phrases prêtes à l'emploi |
| **Input** | Langage courant + bouton → |
| **Média** | Caméra + micro (barre basse) |
| **Panneau 🧠** | Ajout, indexation, recherche savoir (latéral) |

### Mode expert (3 colonnes)

| Colonne | Contenu |
|---------|---------|
| **Gauche** (284 px) | 5 groupes · 24 apps · filtre · thèmes |
| **Centre** | Panneau actif — actions + résultat français |
| **Droite** | CPU, cluster, Wi‑Fi/BT, créations live |

---

## Ergonomie des modules

Variable `GAIA_SIMPLE_UI=1` (défaut) : gros boutons, résultat en français, JSON repliable.

| Tier | Exemples |
|------|----------|
| 🟢 Quotidien | Chat, Agenda, Fichiers, Savoir, Voix |
| 🎨 Créer | Rêves, 3D, Images, Unreal |
| 📬 Communication | Courriel, Réseau (confirmation Trust) |
| 🏠 Maison | Domotique, Sense, Vision |
| 🚀 Avancé | Autopilot, Skills, Fleet |
| 🔧 Technique | Terminal, Santé, GitHub |

Référence : `core/module_ergonomics.py` · [APPS.md](APPS.md)

---

## Données et configuration

Toutes les données vivent sous **`GAIA_BASE`** (voir [CONFIG.md](CONFIG.md)) :

```text
{GAIA_BASE}/
├── config/gaia.json
├── knowledge_ingest/      # notes ajoutées au savoir
├── memory/                # faits mémorisés
├── docs/knowledge/        # sync index savoir
├── state/network_sim.json
├── faces/, models/, logs/, agenda/
```

---

## Tests

```bat
Lancer-Tests-GUI.bat
pytest tests/test_module_ergonomics.py -v
```

Skip forcé : `set GAIA_SKIP_GUI_TESTS=1`

---

## Suite

- [**GUIDE-NOVICE-MINIMAL.md**](tuto/GUIDE-NOVICE-MINIMAL.md) — tutoriel principal
- [ARCHITECTURE.md](ARCHITECTURE.md) — couches système
- [APPS.md](APPS.md) — les 24 applications
- [AGENTS-SPECIALISES.md](AGENTS-SPECIALISES.md) — les 7 agents
