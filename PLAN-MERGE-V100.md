# Plan de merge V100 — `Ga-ia-pro-merged` → `main`

> Objectif : intégrer les livrables V1–V100 validés sur `Ga-ia-pro-merged` vers `main` par phases, sans régression Trust=0 ni régression offline.
> Référence : [`FEUILLE-DE-ROUTE-GAIA-OPAL-V100.md`](FEUILLE-DE-ROUTE-GAIA-OPAL-V100.md)

## Vue d’ensemble

| Phase | Périmètre | Critère de sortie |
|-------|-----------|-------------------|
| **P0** | Live + perf image + doc V100 | V2–V5 opérationnels ; V71 torch.compile ; feuille de route restaurée |
| **P1** | Chemins portables + RAG | V6/V9 ; zéro `D:\Gaia` ; `markitdown_ingest` gracieux |
| **P2** | Mémoire agent + cluster | Qdrant / `task_canvas` actifs ; jalon **M1** validé |
| **P3** | Horizon open source | V95–V100 (licence, contrib, manifeste) |

---

## Phase P0 — Fondations visibles

**Volumes :** V2, V3, V4, V5, V71 · doc V100

| Livrable | Action merge |
|----------|--------------|
| V2–V3 Live Créations | Panneau feed, bus `creations_bus`, filtres, viewer plein écran |
| V4–V5 Qualité image | `image_quality.py`, `ImageGenPanel`, presets, seed lock |
| V71 torch.compile | Compilation transformer/VAE, warmup, fallback si torch absent |
| Doc V100 | Restaurer / valider `FEUILLE-DE-ROUTE-GAIA-OPAL-V100.md` sur `main` |

**Tests P0 :** `pytest tests/` · `Lancer-Phase-Correction.bat` · génération image SIM exit 0.

---

## Phase P1 — Portabilité & ingestion

**Volumes :** V6, V9

| Livrable | Action merge |
|----------|--------------|
| V6 Audit chemins | Remplacer littéraux `D:\Gaia` → `GAIA_BASE` (`rag_docs`, `alerts`, `gaia.json`, `prompt_contract`, caméra legacy) |
| V9 RAG docs | `markitdown_ingest.py` (import gracieux) ; `rag_docs.py` BASE→`GAIA_BASE` ; extensions étendues |
| Rapport | Publier / mettre à jour `RAPPORT-AUDIT-QUALITE.md` |

**Tests P1 :** `python os.py audit` · ingestion document test hors ligne · aucun chemin absolu Windows en dur.

---

## Phase P2 — Mémoire & cluster M1

**Volumes :** V14 (partiel), E (V41–V42), F (V58) · jalon **M1**

| Livrable | Action merge |
|----------|--------------|
| Qdrant | Activer `modules/vector_store` / index embeddings local (embedded ou service local) |
| `task_canvas` | Mémoire court terme agent ; branchement `agent_loop` ; config `task_canvas_enabled` |
| Cluster M1 | SMB partage `gaia`, mapping `z:` (`\\10.0.0.2\gaia`), Ollama remote `10.0.0.1:11434` |

**Tests P2 :** `tests/test_task_canvas.py` · ping cluster · crawl→Qdrant SIM si matériel absent.

---

## Phase P3 — Horizon V95–V100

**Volumes :** V95–V100 (catégorie J)

| Livrable | Action merge |
|----------|--------------|
| V95 Open source | `LICENSE` (MIT), `CONTRIBUTING.md`, modèles d’issues |
| V96 Charte Trust=0 | Consolidation `docs/TRUST-AND-SECURITY.md` |
| V97–V99 | Export données, doc vivante, pédagogie (selon priorité) |
| V100 Manifeste | Document de vision et valeurs (`docs/MANIFESTE-GAIA.md` ou section README) |

**Tests P3 :** revue légale licence · liens doc · checklist release (CHANGELOG, tag).

---

## Ordre d’exécution recommandé

```
P0 (merge immédiat, faible risque)
  ↓
P1 (refactor chemins — PR dédiée, review architecture)
  ↓
P2 (infra optionnelle — feature flags, dégradation gracieuse)
  ↓
P3 (gouvernance & communication — sans impact runtime critique)
```

Chaque phase : branche `cursor/merge-pN-<sujet>-<id>` → PR vers `Ga-ia-pro-merged` → validation terrain → fast-forward `main` + tag `v1.x-pN`.
