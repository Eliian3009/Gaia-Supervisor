# Cursor Agent Skills — Gaia-Supervisor

Skills [Agent Skills](https://cursor.com/docs/context/skills) chargées automatiquement par Cursor Agent et les Cloud Agents sur ce dépôt.

## Superpowers (obra/superpowers)

Méthodologie agentique : brainstorming, TDD, debug systématique, plans, revues, subagents, etc.

| Skill | Usage |
|-------|--------|
| `using-superpowers` | Démarrage — invoquer les skills pertinents avant toute action |
| `brainstorming` | Avant tout travail créatif / nouvelle feature |
| `writing-plans` | Spec ou tâche multi-étapes → plan avant code |
| `executing-plans` | Exécuter un plan écrit (session séparée) |
| `subagent-driven-development` | Plan avec tâches indépendantes dans la session |
| `test-driven-development` | Feature ou bugfix — TDD red/green |
| `systematic-debugging` | Bug, test fail, comportement inattendu |
| `verification-before-completion` | Avant de dire « terminé » ou ouvrir une PR |
| `requesting-code-review` | Fin de feature / avant merge |
| `receiving-code-review` | Traiter un retour de revue |
| `dispatching-parallel-agents` | 2+ tâches indépendantes |
| `using-git-worktrees` | Isolation git pour une feature |
| `finishing-a-development-branch` | Tests OK → merge / PR / cleanup |
| `writing-skills` | Créer ou modifier des skills |

**Source :** [github.com/obra/superpowers](https://github.com/obra/superpowers) (MIT)  
**Version vendue :** voir `.cursor/skills/superpowers/VERSION`

### Mise à jour

```bash
./scripts/sync-superpowers-skills.sh
```

## Gaia (runtime local)

Les skills métier Gaia-Opal (`wifi-force`, `rag-query`, …) restent dans [`skills/`](../skills/) à la racine — format ToolRegistry / `core.skills`, distinct de `.cursor/skills/`.
