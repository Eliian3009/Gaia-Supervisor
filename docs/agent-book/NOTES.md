# AI Agent Book — notes Gaia (FR)

Source: bojieli/ai-agent-book — *Agent = LLM + Context + Tools*.

## Application Gaia

| Couche | Implémentation |
|--------|----------------|
| LLM | Ollama / omniroute_local / litellm offline |
| Context | agent_loop observations, RAG, skills, CRG |
| Tools | ToolRegistry + bridges integrations |

## Harness

Le moat n'est pas le modèle : c'est la boucle O-R-A-V, les budgets (`energy_autonomy`), l'audit Autopilot et les skills.

Voir skill `agent-formula`.
