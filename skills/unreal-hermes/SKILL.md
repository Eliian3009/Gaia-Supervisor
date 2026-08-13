---
name: unreal-hermes
description: Coder Unreal Engine 5 via le superviseur Hermes et le pont Gaia (Remote Control + génération C++).
tags: [unreal, ue5, hermes, coding, gamedev]
trust: manual_trust0
---

# Unreal Engine × Hermes — Skill Gaia

## Rôle

Hermes **supervise** (planifie, relit, tranche) — Gaia **exécute** (génère C++, appelle l'éditeur, compile).

Ne jamais écrire de sources sans `confirm=True` après revue Hermes (Trust=0).

## Prérequis

1. **Projet UE5** — `unreal_project_path` dans `config/gaia.json`
2. **Remote Control API** — plugin activé, éditeur ouvert
3. **Ollama** local — génération C++ (`nemotron-nano:9b` ou `qwen2.5-coder`)
4. **Hermes cloud** (optionnel) — `hermes_base` pour revue qualité

```json
{
  "unreal_project_path": "C:\\Users\\Vous\\Documents\\Unreal\\MonJeu\\MonJeu.uproject",
  "unreal_engine_root": "C:\\Program Files\\Epic Games\\UE_5.4",
  "unreal_remote_control_host": "127.0.0.1",
  "unreal_remote_control_port": 30010,
  "hermes_base": "http://votre-portail-hermes:8000/api"
}
```

## Outils ToolRegistry / MCP

| Outil | Action |
|-------|--------|
| `unreal_status` | État projet + Remote Control |
| `unreal_project_info` | Lit le .uproject |
| `unreal_list_source` | Liste .h/.cpp sous Source/ |
| `unreal_read_source` | Lecture fichier (safe) |
| `unreal_generate_cpp` | Génération C++ via Ollama |
| `hermes_review_unreal` | Revue via portail Hermes |
| `hermes_unreal_workflow` | Génère + revue (+ write optionnel) |
| `unreal_write_source` | Écriture (confirm=True) |
| `unreal_remote_call` | Appel UObject Remote Control |
| `unreal_editor_command` | Commande console UE |
| `unreal_build` | Compilation UBT |

## Workflow validé (3 boucles — comme OpenCode)

1. **Hermes** décrit la modification (Blueprint ou C++) et les fichiers impactés
2. **Gaia** génère le C++ (`unreal_generate_cpp`) et compile mentalement
3. **Hermes** relit (`hermes_review_unreal`) — présente le diff
4. **Utilisateur** valide → `unreal_write_source(..., confirm=True)`
5. **Gaia** compile (`unreal_build`) et pilote l'éditeur (`unreal_editor_command`)

## Exemples Autopilot / Chat

- *« statut unreal »* → `unreal_status`
- *« liste les sources unreal »* → `unreal_list_source`
- *« génère un actor qui tourne sur Z »* → `hermes_unreal_workflow`
- *« compile le projet unreal »* → `unreal_build`
- *« unreal play in editor »* → `unreal_editor_command("ce PlayInEditor")`

## Cluster Gaia (Puissance + Mini-PC)

| Nœud | Rôle Unreal |
|------|-------------|
| **PC Puissance** (10.0.0.1) | Éditeur UE, UBT, Remote Control, Ollama lourd |
| **Mini-PC Hermes** (10.0.0.2) | `prompt_proxy` — brouillons compacts pour le cloud |
| **Hermes cloud** | Superviseur, revue, plan multi-fichiers |

## Mode SIM

`GAIA_UNREAL_BACKEND=sim` ou `unreal_project_path` vide → réponses simulées (tests CI).

## Limitations

- Pas de Blueprint graph edit (Remote Control C++ / console seulement en v1)
- Live Coding non câblé — recompiler via `unreal_build`
- Hermes cloud requis pour revue distante (`hermes_base`)
