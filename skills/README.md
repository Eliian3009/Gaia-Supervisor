# Skills Gaia — format Agent Skills (SKILL.md)



Compatible [anthropics/skills](https://github.com/anthropics/skills) / [agentskills.io](https://agentskills.io/specification),

**offline Trust=0** (pas de runtime Claude cloud).



## Structure



```

skills/

  <kebab-name>/

    SKILL.md          # obligatoire (frontmatter name + description)

    references/       # optionnel

    scripts/          # optionnel

    assets/           # optionnel

```



## API



```python

from core.skills import list_skills, match_skills, get_skill, apply_skill

list_skills()

match_skills("force wifi")

get_skill("wifi-force")

```



Outils ToolRegistry : `skills_list`, `skills_get`, `skills_match`, `skills_status`.



Chat Opal : commande `skills` / `skill <nom>` ; match auto sur intentions.



## Créer une skill



```bash

# via scaffolder (template templates/skill/SKILL.md.tmpl)

# ou à la main :

mkdir -p skills/ma-skill && $EDITOR skills/ma-skill/SKILL.md

```



## Skills livrées



| Skill | Déclenchement |

|-------|----------------|

| wifi-force | Wi-Fi / force / Trust=0 réseau |

| rag-query | docs / RAG / vector_store |

| trust-zero | sécurité / confirmations |

| cluster-status | ping / santé / topo RJ45 |

| maj1-inject | kit Maj1 LLM/RAG/Proxy |

| (skills GAIA importés) | Skills natifs Gaia (ex-Projet-JARVIS MIT) |

