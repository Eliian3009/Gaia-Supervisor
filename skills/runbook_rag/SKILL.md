---
name: runbook_rag
description: Ingestion et recherche vectorielle de runbooks avec scrubbing PII/secrets
category: developpement
---

# Runbook RAG

Ingestion et recherche vectorielle de runbooks avec scrubbing PII/secrets

## Runbook RAG
1. **Scrub la requete** avec sanitize.scrub() avant tout embedding
2. **Recherche** via VectorService.search() — ne pas creer de service parallele
3. **Scrub les excerpts** retournes avant de les renvoyer (PII/secrets dans les runbooks)
4. **Filtre optionnel** par service via metadata["service"]
5. **Hash dedup** : chaque chunk a un metadata["hash"] sha256 pour skipper les increments inchanges
