# Maj1 — Kit d'injection LLM / RAG / Proxy

Injection optionnelle dans Gaia-Supervisor (Trust=0, offline-first).

## Norme offline

1. **Aucun provider cloud par défaut** — Ollama local / PC Puissance `10.0.0.1:11434`.
2. Contrat API : `gaia_common.ok(**data)` / `err(msg, code=...)`.
3. Deps optionnelles : si absentes, `info().available=False` mais le module reste **injectable**.
4. Données sous `GAIA_BASE` uniquement (`memory/vectors`, `docs/crawl`).
5. Pas de télémetrie tierce (DSPy/LiteLLM cloud désactivés par construction).

## Modules livrés (`modules/`)

| Module | Rôle | Dep optionnelle |
|--------|------|-----------------|
| `vector_store` | Store vecteurs local (cosinus bag-of-words) | stdlib |
| `litellm_pipeline` | Chat routé Ollama (LiteLLM si présent) | litellm |
| `proxy_manager` | Routage direct/mesh vers ollama_base | stdlib |
| `instructor_pipeline` | Sorties structurées JSON | instructor |
| `outlines_pipeline` | Contraintes / choix (regex fallback) | outlines |
| `dspy_pipeline` | Mini-programmes Q→A | dspy |
| `crawl4ai_store` | Ingest texte/URL → docs locaux | crawl4ai |

Chaque module expose au minimum :

```python
info() -> {"ok": True, "module": "...", "offline": True, ...}
status() -> {"ok": True, ...}
```

## Installation deps (optionnel)

```bash
pip install -r Maj1/requirements-maj1.txt
```

Sans ces deps, `inject_maj1.py` doit quand même afficher **7/7 OK** (modules importables + `info()`).

## Vérification

```bash
python Maj1/inject_maj1.py
# Attendu : Maj1 injection 7/7 OK
```

## Branchement Opal / ToolRegistry

Après scan `kernel.tool.get_tool_registry()`, les fonctions documentées (`info`, `status`, `upsert`, `chat`, …) apparaissent comme outils. Aucune clé API externe n’est requise.
