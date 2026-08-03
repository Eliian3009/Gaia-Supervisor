---
name: maj1-inject
description: Kit Maj1 LLM/RAG/Proxy offline. Utiliser pour vector_store, litellm_pipeline, proxy_manager, instructor, outlines, dspy, crawl4ai_store, ou vérifier inject_maj1.py 7/7.
license: local-offline
compatibility: Gaia-OS Maj1; Ollama local only
metadata:
  author: gaia
  docs: Maj1/INJECT.md
---

# Maj1 inject

## Vérif

```bash
python Maj1/inject_maj1.py
# Attendu : 7/7 OK
```

## Modules

- `vector_store` — vecteurs locaux
- `litellm_pipeline` — chat → Ollama
- `proxy_manager` — routage direct/mesh
- `instructor_pipeline` / `outlines_pipeline` / `dspy_pipeline`
- `crawl4ai_store` — ingest local

## Norme

Deps optionnelles OK si absentes (`available=False`). Aucun provider cloud.
