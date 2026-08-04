# Pipelines LLM v2.0 — LiteLLM · DSPy · Qdrant

*Squelettes livrés en avance — **désactivés par défaut**.*

| Module | Flag `gaia.json` | Rôle |
|--------|------------------|------|
| `modules/litellm_router.py` | `litellm_enabled` | Routage multi-modèles |
| `modules/dspy_pipelines.py` | `dspy_enabled` | Prompts structurés agent |
| `modules/qdrant_index.py` | `qdrant_enabled` | RAG vectoriel |

Activation future :

```json
{
  "litellm_enabled": false,
  "dspy_enabled": false,
  "qdrant_enabled": false,
  "qdrant_url": "http://127.0.0.1:6333"
}
```

Tests squelette : `pytest tests/test_v2_skeleton.py`
