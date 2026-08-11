# 🏗️ Gaia-Opal V600 — Architecture Cible

## Contexte
- Tag courant : `v5.0.1-opal-transition` (kernel/transition_bridge.py + skin UI intégrés)
- Modules : ✅ 401 (v100-v500), 200 transition v301-v500 chargés par `transition_bridge.py`
- Prochain jalon : **autonomie opérationnelle** — Ga-ia agit sans intervention

## 🔷 4 Piliers V600

| Pilier | Description | Modules V600 | Priorité |
|--------|-------------|--------------|----------|
| **Jumeaux Autonomes** | Orchestration multi-modèles + équipes spécialisées | V601-V620 (20) | ⬜ Haute |
| **Ordonnanceur Prédictif** | Planification proactive, routing modèle adaptatif | V621-V640 (20) | ⬜ Haute |
| **Ga-ia Proactive** | Assistant anticipatif (notifications, tasks récurrents) | V641-V660 (20) | ⬜ Moyenne |
| **Routing Multi-modèle** | Load-balancing LLM local + cloud (Ollama/Nous) | V661-V680 (20) | ⬜ Moyenne |

## 📊 Statut Global Projet (V600)

| Plage | Modules | Tests | Couverture | État |
|-------|---------|-------|------------|------|
| v100-v200 | 51 | 36+ | 71% | ✅ Validé |
| v201-v245 | 45 | 32 | 71% | ✅ Validé |
| v246-v300 | 55 | — | — | ✅ Transition |
| v301-v400 | 100 | — | — | ✅ Transition chargé |
| v401-v500 | 100 | — | — | ✅ Transition chargé |
| **v600** | **20** | 0 | 0% | 🔲 Roadmap V600 |
| **Total** | **471** | ~125+ | ~27% | En construction |

## 🛠️ Tasks V600

- [ ] `V601` : `kernel/multi_agent.py` — coordinateur d'équipes (nemotron + 4 agents)
- [ ] `V602` : `kernel/predictive_scheduler.py` — ordonnanceur prédictif
- [ ] `V641` : `modules/proactive_agent.py` — Ga-ia proactive (notifications + recurring tasks)
- [ ] `V661` : `modules/multi_model_router.py` — load-balancing local/cloud

## 🔗 Liens inter-modules

```mermaid
graph TD
    V601_MultiAgent -- orchestre --> V641_ProactiveAgent
    V621_PredictiveScheduler -- planifie --> V601_MultiAgent
    V661_MultiModelRouter -- alimente --> V601_MultiAgent
    transition_bridge -- dispatch --> V600_*
```

## 🔄 Prochaine Action
Créer `V601` : coordinateur multi-agent dans `kernel/multi_agent.py`.