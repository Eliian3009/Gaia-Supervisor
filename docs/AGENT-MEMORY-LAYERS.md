# Mémoire agent — couches L0–L3 + Task Canvas

*Planifié v2.1 · module : `modules/task_canvas.py` · référence : [TencentDB Agent Memory](https://github.com/TencentCloud/TencentDB-Agent-Memory) (MIT)*

**Philosophie Gaia :** implémentation **Python native**, 100 % local, fichiers auditables — pas de plugin npm.

---

## Problème (vidéo / Tencent)

Sur une tâche longue, l'agent renvoie à chaque tour :
- instructions + historique + **sorties outils énormes** (logs, fichiers, stack traces)

→ tokens, lenteur, perte de précision. Un million de tokens ≠ vraie mémoire.

---

## Solution Gaia v2.1

| Couche | Rôle | Stockage Gaia |
|--------|------|---------------|
| **Court terme** | Carte Mermaid + offload refs | `task_canvas.py` |
| **L0** | Conversation brute | `learning_log.jsonl` + `canvas/*.json` |
| **L1** | Faits / préférences | `memory_store.remember` |
| **L2** | Scénarios / projets | `memory_store.query` + Qdrant v2.0 |
| **L3** | Persona | `profiles.py` (M13) |

### Court terme — Task Canvas

```
agent_loop.act()
    ↓
sortie outil > 400 caractères ?
    ├─ oui → memory/refs/{session}/{node_id}.md
    └─ non → résumé inline
    ↓
memory/canvas/{session}.json  (nœuds + liens)
    ↓
prompt agent ← flowchart Mermaid compact
    ↓
besoin du détail ? → load_ref(session, node_id)
```

---

## Activation

```json
{
  "task_canvas_enabled": true,
  "task_canvas_offload_min_chars": 400,
  "task_canvas_mermaid_max_chars": 4000
}
```

---

## Outils ToolRegistry

| Outil | Rôle |
|-------|------|
| `task_canvas_status` | État module |
| `task_canvas_mermaid` | Carte Mermaid session (`session_id`) |
| `task_canvas_load_ref` | Drill-down preuve (`session_id`, `node_id`) |
| `memory_layers` | Cartographie L0–L3 |

---

## Intégration `agent_loop`

| Point | Comportement si `task_canvas_enabled` |
|-------|--------------------------------------|
| `act()` | `record_action()` après chaque outil |
| `reason()` | Injecte Mermaid dans `_build_reasoning_context` |

---

## Jalons L7

| # | Étape | Critère |
|---|-------|---------|
| L7.1 | `task_canvas.py` + hook | ✅ squelette |
| L7.2 | Extraction L0→L1 async | facts dans `memory_store` |
| L7.3 | Hybrid retrieval | BM25 + FAISS/Qdrant |
| L7.4 | L3 Persona | fusion `profiles.yaml` M13 |
| L7.5 | Bench Autopilot | −tokens mesuré sur tâche 20+ tours |

---

## vs TencentDB Agent Memory

| Aspect | Tencent | Gaia |
|--------|---------|------|
| Stack | npm / OpenClaw | Python / PyQt6 |
| Stockage | SQLite + sqlite-vec | FAISS + refs/ markdown |
| Trust=0 | Partiel | Fichiers lisibles, local |
| Plugin | OpenClaw | Hook `agent_loop` natif |

---

## Liens

- `config/agent_memory_layers.json`
- `FEUILLE-DE-ROUTE.md` tâche **L7**
- `modules/memory_store.py` (L1–L2 existant)
- `docs/V2-LLM-PIPELINES.md` (Qdrant L2)
