# Gaia-Supervisor — instructions agents

## Cursor Agent Skills (Superpowers)

Ce dépôt inclut [obra/superpowers](https://github.com/obra/superpowers) dans `.cursor/skills/superpowers/`.

**Règle :** avant implémentation, debug ou revue, lire le `SKILL.md` pertinent (ex. `brainstorming`, `test-driven-development`, `systematic-debugging`, `verification-before-completion`).

Index : [`.cursor/skills/README.md`](.cursor/skills/README.md)

Mise à jour des skills vendus :

```bash
./scripts/sync-superpowers-skills.sh
```

## Gaia-Opal (runtime)

- Skills métier offline : [`skills/`](skills/) (ToolRegistry, chat Ga-ia)
- Tests : `TEST_LOG.md` + `pytest` / smoke GUI
- Branches agent : `cursor/<descriptif>-055a`
