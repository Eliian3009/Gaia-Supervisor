# Unreal Engine × Hermes — Coder avec UE5 via Gaia

Guide pour piloter Unreal Engine 5 depuis Ga-ia / Hermes (superviseur cloud + Ollama local).

## Architecture

```
Hermes (cloud)     → planifie, relit, tranche
       ↓
Gaia-Opal (chat)   → unreal_generate_cpp / hermes_review_unreal
       ↓
Ollama local       → génération C++ UE5
       ↓
Unreal Editor      → Remote Control API (port 30010)
       ↓
UBT                → unreal_build (compilation)
```

## Configuration

Édite `%USERPROFILE%\Gaia\config\gaia.json` :

```json
{
  "unreal_project_path": "C:\\Users\\Vous\\Documents\\Unreal\\MonJeu\\MonJeu.uproject",
  "unreal_engine_root": "C:\\Program Files\\Epic Games\\UE_5.4",
  "unreal_remote_control_host": "127.0.0.1",
  "unreal_remote_control_port": 30010,
  "hermes_base": "http://votre-portail-hermes:8000/api",
  "chat_model": "nemotron-nano:9b"
}
```

### Activer Remote Control dans Unreal

1. Ouvre ton projet dans l'éditeur UE5
2. **Édition → Plugins** → active **Remote Control API**
3. Redémarre l'éditeur
4. Vérifie : `http://127.0.0.1:30010/remote/info` répond

## Utilisation

### Interface Gaia-Opal

**Module 3D** (mode expert) → section **Unreal Engine × Hermes** :
- Statut UE, Sources, Générer C++, Revue Hermes, Build

### Chat (langage naturel)

| Phrase | Action |
|--------|--------|
| « statut unreal » | Vérifie projet + Remote Control |
| « liste sources unreal » | Fichiers C++ du projet |
| « code unreal un actor qui tourne » | Génère C++ via Ollama |
| « hermes unreal workflow … » | Génère + revue Hermes |
| « compile unreal » | Lance UBT |

### Autopilot

```text
Enqueue goal: hermes_unreal_workflow prompt="Actor collectible avec overlap"
```

### Terminal (ToolRegistry)

```python
from modules.unreal_bridge import hermes_unreal_workflow
hermes_unreal_workflow("Crée un GameMode qui spawn 10 cubes")
```

## Workflow Hermes (Trust=0)

1. **Générer** — `unreal_generate_cpp(prompt)`
2. **Revoir** — `hermes_review_unreal(code)` (cloud ou local)
3. **Valider** — tu lis la revue dans le chat
4. **Écrire** — `unreal_write_source(path, code, confirm=True)`
5. **Compiler** — `unreal_build()`
6. **Tester** — `unreal_editor_command("ce PlayInEditor")`

L'écriture est **bloquée** sans `confirm=True` (Trust=0).

## Cluster (Puissance + Mini-PC Hermes)

| Machine | Rôle |
|---------|------|
| **PC Puissance** (10.0.0.1) | Unreal Editor, UBT, Ollama lourd, MCP `:8001` |
| **Mini-PC** (10.0.0.2) | Brouillons via `prompt_proxy` pour économiser tokens Hermes |
| **Hermes cloud** | Superviseur multi-fichiers, revue qualité |

Sur le Mini-PC, configure `ollama_base` vers `http://10.0.0.1:11434` pour la génération distante.

## Mode test (SIM)

```bat
set GAIA_UNREAL_BACKEND=sim
pytest tests/test_unreal_bridge.py
```

## Skill agent

`skills/unreal-hermes/SKILL.md` — patterns pour Autopilot et agents MCP.

## Limitations v1

- Pas d'édition Blueprint graphique
- Live Coding non câblé — recompiler après chaque changement
- `hermes_base` requis pour revue cloud (sinon fallback `code_reviewer` local)

## Setup complet (tutoriel copier-coller)

### 1. Prérequis

| Outil | Version | Vérif |
|:-----|:-------:|:-----:|
| Unreal Engine | 5.8.1 (Epic Launcher) | `UE_5.8` |
| Visual Studio | 2022 (Desktop C++) | `cl.exe` |
| .NET | 10 | `dotnet --version` |
| Git | 2.x | `git --version` |

**Remote Control** : `.uproject` → `"Plugins":[{\"Name\":\"RemoteControl\",\"Enabled\":true}]`.

### 2. Cloner le projet

```bat
git clone D:\Gaia-Unreal\GaiaTestProject D:\UnrealProjects\GaiaTestProject
cd D:\UnrealProjects\GaiaTestProject
```

### 3. Build UBT (compilation)

Depuis **Developer Command Prompt VS2022** :

```bat
cd D:\UnrealProjects\GaiaTestProject
"C:\Program Files\Epic Games\UE_5.8\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun ^
  -project="D:\UnrealProjects\GaiaTestProject\GaiaTestProject.uproject" ^
  -noP4 -platform=Win64 -clientconfig=Development -serverconfig=Development ^
  -cook -allmaps -build -stage -pak -archive -archivedirectory="D:\UnrealProjects\GaiaTestProject\Releases"
```

OU pour un build C++ rapide (sans cooked) :

```bat
"C:\Program Files\Epic Games\UE_5.8\Engine\Build\BatchFiles\Build.bat" GaiaTestProject Win64 Development ^
  -Project="D:\UnrealProjects\GaiaTestProject\GaiaTestProject.uproject" ^
  -waitmutex
```

### 4. Ouvrir l'éditeur et spawner l'actor

```bat
"C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" ^
  "D:\UnrealProjects\GaiaTestProject\GaiaTestProject.uproject"
```

Depuis Gaia :

```python
from modules.unreal_bridge import unreal_editor_command
unreal_editor_command("spawn actor ToiletWithHumanHead at 0 0 0")
unreal_editor_command("ce PlayInEditor")
```

### 5. Pièges connus (EVITE CES ERREURS)

| Erreur | Cause | Fix |
|:------|:-----|:----|
| `error MSB3073` | Target.cs manquant ou LoadingPhase Wrong | `.Target.cs` avec `bUseExplicitOrSharedPCHs` + `Default` LoadingPhase |
| `Could not find module 'RemoteControl'` | Plugin désactivé | RemoteControl=True dans .uproject + rebuild |
| Actor invisible en PIE | RootComponent pas assigné | `RootComponent = Root` dans le constructeur (OK dans GaiaTestProject) |
| `bOverrideBuildEnvironment` manquant | BuildTools interprète mal | Laisser le .Target.cs de base, ne pas custom BuildEnvironment |
| 429 Rate Limit | Trop d'appels LLM Ollama | Utiliser le Mini-PC (10.0.0.2) comme `prompt_proxy` |

### 6. .gitignore du projet (versionner Source/ + Content/)

```
Binaries/
Intermediate/
Saved/
DerivedDataCache/
*.db
```

## Suite

- [BUILD-AND-INSTALL.md](BUILD-AND-INSTALL.md) — installateur Ga-ia
- [CONFIG.md](CONFIG.md) — variables `GAIA_BASE`
- [docs/archive/OPENCODE_MODE.md](archive/OPENCODE_MODE.md) — workflow Hermes superviseur
