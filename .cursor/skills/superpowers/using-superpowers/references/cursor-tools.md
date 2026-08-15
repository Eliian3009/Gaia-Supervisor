# Cursor / Cloud Agent — Superpowers

## Skill discovery

- Projet : `.cursor/skills/` (dont `superpowers/<skill>/SKILL.md`)
- Global VM : `~/.cursor/skills-cursor/` (env-setup, etc.)

Invoquer un skill = lire `SKILL.md` avec l'outil Read **avant** d'agir.

## Outils courants

| Besoin | Outil |
|--------|--------|
| Explorer le code | Grep, Glob, Read, Task (explore) |
| Exécuter tests / scripts | Shell (tmux si long-running) |
| PR / CI | ManagePullRequest |
| Subagents parallèles | Task avec `subagent_type` adapté |
| Vérification GUI | RecordScreen, computerUse si disponible |

## Gaia-Supervisor

- Journal de tests : `TEST_LOG.md` à la racine (format imposé par le projet)
- Skills Gaia runtime : `skills/` + `core.skills` (≠ `.cursor/skills/`)
- Branches Cloud Agent : `cursor/<nom>-055a`

## verification-before-completion

Avant « terminé » ou PR : exécuter les commandes de vérification réelles (`pytest`, smoke UI, export registry si outils touchés) et consigner dans `TEST_LOG.md` si c'est une tâche de test.
