---
name: jarvis-portable
description: Pont skills Projet-JARVIS portable (lib/config/skills.json). Importe les skills activées depuis D:/Jarvis portable vers le catalogue Gaia offline.
license: MIT-compatible
compatibility: Gaia-OS
metadata:
  author: gaia
  source: jarvis-portable
  tools: skills_list skills_match skills_registry_status
---

# Jarvis portable → Gaia

## Rôle

Gaia lit le registre **Jarvis portable** (`lib/config/skills.json`) et fusionne les skills activées avec le catalogue local `skills/`.

## Chemins par défaut

| Clé `gaia.json` | Défaut Windows |
|-----------------|----------------|
| `jarvis_skills_json` | `D:\Jarvis portable\lib\config\skills.json` |
| `jarvis_skills_dir` | `D:\Jarvis portable\lib\skills` |

## Formats `skills.json` supportés

1. **Toggle map** (jarvis-os) : `{ "skills": { "network": true, "git": false } }`
2. **Catalogue** : `{ "skills": [ { "name": "network", "enabled": true, "path": "..." } ] }`
3. **Liste** : `{ "enabled": ["network", "memory"] }`
4. **Entries** (agents) : `{ "entries": [ { "path": "/chemin/skill" } ] }`

## Résolution

Pour chaque skill activée, Gaia cherche dans l'ordre :

- `{skills_dir}/{name}/SKILL.md`
- `{skills_dir}/{name}.md`
- module Python `{name}/__init__.py` ou `{name}.py` (stub descriptif)

Les skills **locales Gaia** (`skills/`) priment en cas de conflit de nom.

## Activation

```json
{
  "jarvis_skills_enabled": true,
  "jarvis_skills_json": "D:/Jarvis portable/lib/config/skills.json",
  "jarvis_skills_dir": "D:/Jarvis portable/lib/skills"
}
```

## Outils

- `skills_list` / `skills_match` — catalogue fusionné
- `skills_registry_status` — état du pont Jarvis
