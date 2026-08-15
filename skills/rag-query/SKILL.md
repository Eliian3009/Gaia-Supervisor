---
name: rag-query
description: Recherche documentaire RAG locale. Utiliser pour questions sur docs indexés, PDF, mémoire, vector_store ou crawl local. 100% offline sous GAIA_BASE.
license: local-offline
compatibility: Gaia-OS offline; rag_docs, vector_store, crawl4ai_store
metadata:
  author: gaia
  app: files
  tools: docs_query index_docs upsert
---

# RAG query (local)

## Étapes

1. Preferer `docs_query` (alias `rag_docs.query`) / app **Fichiers**.
2. Si Maj1 actif : `vector_store.query(text)` pour similarité locale.
3. Ingest manuel : `crawl4ai_store.ingest_text(source, text)` (pas d'exfil).
4. Répondre avec extraits locaux uniquement.

## Interdit

- Embeddings / APIs cloud.
- Envoyer le corpus hors machine.
