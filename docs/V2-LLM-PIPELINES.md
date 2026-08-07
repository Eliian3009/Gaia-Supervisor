# Pipelines LLM v2.0 — LiteLLM · DSPy · Qdrant · LocalAI

*Squelettes livrés en avance — **désactivés par défaut**.*

| Module | Flag `gaia.json` | Rôle |
|--------|------------------|------|
| `modules/litellm_router.py` | `litellm_enabled` | Routage multi-modèles (Ollama + backends optionnels) |
| `modules/dspy_pipelines.py` | `dspy_enabled` | Prompts structurés agent |
| `modules/qdrant_index.py` | `qdrant_enabled` | RAG vectoriel |
| **LocalAI** (externe) | `localai_enabled` | Backend multi-modal Puissance — voir `docs/LOCALAI-BACKEND.md` |
| `modules/gaia_trace_export.py` | `trace_export_enabled` (futur) | Export STS → trace-commons — voir `docs/AGENT-TRACES-DATASETS.md` |

**Ollama** reste le backend LLM par défaut du mesh (`ollama_base`). **LocalAI** est une route optionnelle `multimodal` via LiteLLM, pas un remplacement d'Ollama.

Activation future :

```json
{
  "litellm_enabled": false,
  "dspy_enabled": false,
  "qdrant_enabled": false,
  "localai_enabled": false,
  "localai_base": "http://10.0.0.1:8081/v1",
  "inference_routes": {
    "default": "ollama",
    "multimodal": "localai"
  },
  "qdrant_url": "http://127.0.0.1:6333"
}
```

Tests squelette : `pytest tests/test_v2_skeleton.py`
