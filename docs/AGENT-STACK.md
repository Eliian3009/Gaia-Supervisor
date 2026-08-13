# Pile agent Gaia-Opal — guide unique

*MAJ 2026-08-05 · manifest : `config/gaia_apps_manifest.json` · audit : `scripts/agent_reorg_audit.py`*

---

## 1. Vue d'ensemble

```
┌─────────────────────────────────────────────────────────────┐
│  UI PyQt6 (24 apps)  →  Autopilot  →  agent_loop O-R-A-V    │
│       ↓                        ↓              ↓              │
│  ToolRegistry          goal_queue.json    Ollama + bridges   │
│       ↓                        ↓              ↓              │
│  modules/*              Trust=0 policy    skills / task_canvas│
└─────────────────────────────────────────────────────────────┘
         Fleet ──► orca_orchestrator ──► gaia_agents (routeur)
```

| Couche | Fichier | Rôle |
|--------|---------|------|
| **Policy** | `core/autopilot.py` | File goals, kill-switch, bypass Trust=0 |
| **Boucle** | `modules/agent_loop.py` | Observer → Reason → Act → Verify |
| **Routeur UI** | `core/specialist_agents.py` | 7 agents (Savoir, Création, …) — mode simple |
| **Routeur** | `modules/gaia_agents.py` | 5 spécialistes (cyber, vision, …) |
| **Fleet** | `modules/orca_orchestrator.py` | Goals parallèles |
| **Skills** | `core/skills.py` | SKILL.md offline (skills natifs Gaia) |
| **Mémoire** | `modules/task_canvas.py` | Mermaid + refs (v2.1, opt-in) |
| **Outils** | `kernel/tool.py` | ~268 outils — fallback loop |
| **Intégrations** | `core/integrations_registry.py` | 10 adapters offline |

---

## 2. Boucle O-R-A-V (`agent_loop`)

1. **Observer** — contexte goal + fenêtre récente + RAG + task canvas Mermaid
2. **Reason** — plan JSON via Ollama (`head` Mini-PC / `orchestrator` Puissance)
3. **Act** — ponts nommés puis ToolRegistry ; échec honnête si outil inconnu
4. **Verify** — `auto_eval` sur actions critiques ; statut `REVISE` si échec

**Ponts intégrés** (pas ToolRegistry générique) :

| Outil | Module | App Gaia |
|-------|--------|----------|
| `ruview_presence` | `ruview_bridge` | Sense |
| `ruview_claim_check` | `ruview_bridge` | Sense |
| `openship_*` | `openship_deploy` | Deploy |
| `crg_*` | `code_review_graph_bridge` | Code Graph |
| `worldmonitor_brief` | `worldmonitor_feed` | World |
| `orca_spawn` | `orca_orchestrator` | Fleet |
| `omniroute` | `omniroute_local` | Chat |
| `integrations_status` | `integrations_registry` | Skills |

---

## 3. Autopilot & Trust=0

- Queue : `data/autopilot/goal_queue.json`
- Bypass mutations **uniquement** dans `agent_loop` + allowlist :
  `openship_deploy`, `orca_spawn`, `wifi_force`, `confirm_send`, …
- Kill-switch : `GAIA_AUTOPILOT=0`
- UI : `apps/autopilot/panel.py`

---

## 4. Skills & intégrations

| Type | Exemples | Outils ToolRegistry |
|------|----------|---------------------|
| Skills SKILL.md | `wifi-force`, `orca-fleet`, `engineering/*` | `skills_list`, `skills_match` |
| Intégrations | Pi, RuView, Openship, Orca, CRG | bridges + `integrations_status` |
| Skills SKILL.md | `wifi-force`, `orca-fleet`, `engineering/*` + skills JARVIS importés | `skills_list`, `skills_match` |
| Traces HF | trace-commons | `hf_trace_donate`, `gaia_trace_export` |
| Spaces HF | OCR, TRELLIS, Omni-Image | `hf_*` (opt-in) |
| Réorg agents | manifest 24 apps | `gaia_apps_manifest_status`, `gaia_reorg_audit` |

---

## 5. Manifest unifié 24 apps

**Fichier :** `config/gaia_apps_manifest.json` (généré)

```bash
python scripts/agent_reorg_audit.py --build-only
python -c "from core.gaia_apps_manifest import status; print(status())"
```

Fusionne :
- `apps/registry.py` (UI)
- `config/hf_spaces_filters.json` → `gaia_os_stack`
- `core/integrations_registry.py`

---

## 6. Réorganisation assistée par agents

| Étape | Commande | Sortie |
|-------|----------|--------|
| Audit complet | `python scripts/agent_reorg_audit.py` | `AGENT-REORG-latest.md` |
| Relecture étendue | `python scripts/review_loop.py --extended` | `REVIEW-BOUCLE-latest.md` |
| Benchmark réel | `python scripts/benchmark_loop.py` | `BENCHMARK-BOUCLE-latest.md` |
| Skill procédure | `skill gaia-reorg` | `skills/gaia-reorg/SKILL.md` |

### Workflow O-R-A-V réorg

| Phase | Action |
|-------|--------|
| **Observer** | `agent_reorg_audit.py` — inventaire + alignement |
| **Raisonner** | Trier findings AGENT-REORG / REVIEW-BOUCLE |
| **Agir** | Lots ciblés (doc archive, M2 legacy, manifest) |
| **Vérifier** | Re-run audit + benchmark |

### Lots planifiés

| Lot | Contenu | Risque |
|-----|---------|--------|
| **R1** | Manifest + AGENT-STACK + audit | ✅ fait |
| **R2** | Archiver `ROADMAP*.md`, `CODE_PROJET_COMPLET*` → `docs/archive/` | ✅ fait |
| **R3** | M2 suppression legacy stubs | moyen (après P0) |
| **R4** | `modules/agent/` sous-dossiers | élevé (v2.2) |

---

## 7. Liens

| Document | Contenu |
|----------|---------|
| `docs/EQUIPE-AGENTS.md` | 7 agents UI × 24 apps × sidebar |
| `docs/GAIA-OS-SPACES-STACK.md` | 24 apps × Spaces |
| `docs/AGENT-MEMORY-LAYERS.md` | Task canvas L0–L3 |
| `docs/AGENT-TRACES-DATASETS.md` | Datasets HF |
| `docs/INTEGRATIONS.md` | 10 intégrations |
| `docs/TRUST-AND-SECURITY.md` | Trust=0 |
| `skills/gaia-reorg/SKILL.md` | Procédure agent réorg |
