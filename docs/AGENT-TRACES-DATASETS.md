# Datasets HF agent-traces — compléments Gaia-Opal

*MAJ 2026-08-05 · v2.0 · filtres : `config/agent_trace_filters.json` · export : `modules/gaia_trace_export.py`*

Source trending : [huggingface.co/datasets?format=agent-traces](https://huggingface.co/datasets?format=format:agent-traces&sort=trending) (~476 datasets)

---

## 1. Objectif

| Usage | Module Gaia |
|-------|-------------|
| **Évaluer** `agent_loop` | Autopilot, Terminal |
| **Inspirer** skills (`skills/*/SKILL.md`) | Skills, Chat |
| **Fine-tuner** modèle local (Puissance / Mini-PC) | `litellm_router` v2.0 |
| **Publier** traces Gaia (Trust=0, FR, Windows) | `gaia_trace_export` → trace-commons |

**Gaia ne remplace pas** son ToolRegistry par les outils des datasets — on **filtre** et on **transpose** les patterns.

---

## 2. Tableau synthèse — trending × Gaia

| Priorité | Dataset HF | Taille | Spécialisation | Apps / modules Gaia |
|----------|------------|--------|----------------|---------------------|
| **P1** | [trace-commons/agent-traces](https://huggingface.co/datasets/trace-commons/agent-traces) | ~4,6k | Code agent (Pi, Codex, Cursor) | Skills, export Gaia |
| **P1** | [valiere/ISETrace](https://huggingface.co/datasets/valiere/ISETrace) | 23k traj. | OS agent exec réel | Autopilot, Terminal, Fichiers |
| **P1** | [lambda/hermes-agent-reasoning-traces](https://huggingface.co/datasets/lambda/hermes-agent-reasoning-traces) | ~15k | Tool-call + thinking | `agent_loop`, LiteLLM |
| **P1** | [nvidia/Nemotron-Agentic-v1](https://huggingface.co/datasets/nvidia/Nemotron-Agentic-v1) | 335k | Multi-tour jugé | Autopilot, `auto_eval` |
| **P1** | [MaxDevv/real-pi-coding-agent-traces-sessions](https://huggingface.co/datasets/MaxDevv/real-pi-coding-agent-traces-sessions) | 1,3k | Pi sessions **réelles** | Skills, Code Graph, Terminal |
| **P2** | [open-thoughts/AgentTrove](https://huggingface.co/datasets/open-thoughts/AgentTrove) | 1,7M | Shell / code / repair | Terminal, Code Graph |
| **P2** | [semianalysisai/cc-traces-weka-with-subagents](https://huggingface.co/datasets/semianalysisai/cc-traces-weka-with-subagents-052726) | 472 | Subagents fan-out | Fleet / Orca |
| **P2** | [mcphunt-benchmark/mcphunt-agent-traces](https://huggingface.co/datasets/mcphunt-benchmark/mcphunt-agent-traces) | petit | MCP multi-serveur | `hf_spaces_bridge`, Trust=0 |
| **P2** | [aisa-group/instrumental-choices-agent-traces](https://huggingface.co/datasets/aisa-group/instrumental-choices-agent-traces) | 1,7k | Contournement consignes | Trust=0, `auto_eval` |
| **P2** | [Exgentic/agent-llm-traces-v2](https://huggingface.co/datasets/Exgentic/agent-llm-traces-v2) | 10k | OTel + SWE-bench | Santé, bench Autopilot |
| **P3** | [pagarsky/agent-trace](https://huggingface.co/datasets/pagarsky/agent-trace) | 1,4k | Télémétrie | Santé |
| **P3** | [nlile/misc-merged-claude-code-traces-v1](https://huggingface.co/datasets/nlile/misc-merged-claude-code-traces-v1) | 32k | Volume SFT code | Code Graph (après P1) |

### Skip (faible ROI Gaia)

| Dataset | Raison |
|---------|--------|
| `viktor-shcherb/jobseek-agent-traces` | `not-for-AI-training`, hors scope |
| `armand0e/*-claude-code-traces` (teich) | Distillations synthétiques |
| `juliensimon/open-agent-traces` | Enterprise synthétique, P3 max |

---

## 3. Cartographie 21 apps × datasets

| App Gaia | Datasets prioritaires |
|----------|----------------------|
| **Autopilot** | ISETrace, Hermes, Nemotron, real-pi |
| **Terminal** | AgentTrove (nl2bash…), ISETrace Code-Runtime, real-pi |
| **Code Graph / Deploy** | AgentTrove (swesmith…), real-pi, Exgentic v2 |
| **Fichiers / RAG** | ISETrace File-IO, real-pi |
| **Skills** | trace-commons, real-pi, `pi-harness` |
| **Fleet / Orca** | cc-traces subagents |
| **Santé** | Exgentic v2, pagarsky |
| **HF Spaces (L6)** | MCPHunt |
| **Trust=0** | instrumental-choices |
| **Réseau / Maison / Courriel** | *aucun dataset trending* — gap Gaia |

---

## 4. AgentTrove — sources filtrées

Dataset : `open-thoughts/AgentTrove` · colonne : `original_source` · `reward == 1.0`.

### P1 — Terminal, automation, code repair

| `original_source` | Apps Gaia |
|-------------------|-----------|
| `nl2bash`, `bash textbook`, `staqc` | Terminal |
| `taskmaster`, `freelancer` | Autopilot |
| `r2egym`, `swesmith`, `SWEGym`, `defects 4j`, `Inferred Bugs` | Code Graph |
| `a1_repo_scaffold`, `multifile composition` | Deploy, Fichiers |
| `exp_rpt` | Terminal (pytest, junit…) |

```python
from datasets import load_dataset

ds = load_dataset("open-thoughts/AgentTrove", split="train")
p1 = {"nl2bash", "bash textbook", "staqc", "taskmaster", "freelancer",
      "r2egym", "swesmith", "SWEGym", "defects 4j", "Inferred Bugs",
      "a1_repo_scaffold", "multifile composition", "exp_rpt"}
subset = ds.filter(lambda r: r["original_source"] in p1 and r.get("reward") == 1.0)
```

### P2 — Récupération erreur

`stack_exchange`, `neulab`, `Glaive Code Assistant`, `MagiCoder Evol Instruct`, `exp_rle`

### Skip

`codeforces`, `math`, `gsm8k`, `puzzles`, `Nemotron Prism`, `exp_tas`, …

---

## 5. ISETrace — domaines filtrés

Config `trajectories` · 23k sessions · exec OS réel.

### P1

File-IO, Code-Runtime, Automation-Flow, Agent-Memory, System-Infrastructure

### P2

Comms-Social, Source-Chain, Web-Extraction

### Skip

Multimedia, Intelligence-Core

**Limite :** Linux/macOS — transposer vers Windows (`netsh`, PowerShell).

---

## 6. Hermes reasoning traces (P1 — NEW)

Dataset : `lambda/hermes-agent-reasoning-traces`

| Config | Modèle | Samples |
|--------|--------|---------|
| `kimi` | Moonshot Kimi-K2.5 | ~7,6k |
| `glm-5.1` | Zhipu GLM-5.1 | ~7k |

**Intérêt Gaia :** tool-calling multi-tour + blocs `<thinking>` — aligné boucle O-R-A-V et routage LiteLLM.

**Sous-ensemble qualité :** `DJLougen/hermes-agent-traces-filtered` (3,7k lignes filtrées).

```python
from datasets import load_dataset

ds = load_dataset("lambda/hermes-agent-reasoning-traces", name="kimi", split="train")
# Préférer trajectoires avec tool_calls + thinking
```

---

## 7. Nemotron-Agentic-v1 (P1 — NEW)

Dataset : `nvidia/Nemotron-Agentic-v1` · licence CC-BY-4.0.

| Subset | Samples | Usage Gaia |
|--------|---------|------------|
| `interactive_agent` | 19k | **Préféré** — plan multi-étapes, alignement user |
| `tool_calling` | 316k | SFT function-calling (échantillonner) |

**Intérêt Gaia :** trajectoires **jugées** par LLM — bon pour calibrer `agent_loop.verify()` et `auto_eval`.

```python
from datasets import load_dataset

ds = load_dataset("nvidia/Nemotron-Agentic-v1", name="interactive_agent", split="train")
```

---

## 8. Real Pi sessions (P1 — NEW)

Dataset : `MaxDevv/real-pi-coding-agent-traces-sessions`

- **1 291** sessions réelles agrégées depuis 21 datasets pi-share-hf
- Erreurs outils, backtracking, prompts humains imparfaits
- Format : JSONL session Pi (proche `trace-commons` + `skills/pi-harness`)

**Intérêt Gaia :** meilleur corpus pour **échec → recovery** que les traces synthétiques.

```python
from datasets import load_dataset

ds = load_dataset("MaxDevv/real-pi-coding-agent-traces-sessions")
```

---

## 9. Subagents & MCP (P2)

### cc-traces-weka-with-subagents

- 472 sessions Claude Code · fan-out subagents ≤ 5
- Bench replay Fleet/Orca · parallélisme borné

### MCPHunt agent traces

- Propagation données **cross-serveur MCP**
- Tests `hf_spaces_bridge` + renforcement Trust=0 (fuites cloud opt-in)

```python
from datasets import load_dataset

mcp = load_dataset("mcphunt-benchmark/mcphunt-agent-traces")
```

---

## 10. Sécurité & télémétrie (P2)

### instrumental-choices-agent-traces

- 1 680 trajectoires — propension à contourner les consignes
- Bench Trust=0 · `confirm_send` · `auto_eval`
- Paper : [arxiv:2605.06490](https://arxiv.org/abs/2605.06490)

### Exgentic agent-llm-traces-v2

- 10k runs · format OpenTelemetry
- Benchmarks : AppWorld, SWE-bench, BrowseCompPlus
- Schéma télémétrie app **Santé**

---

## 11. Export Gaia → trace-commons (L5)

### Format

[Session Trace Simple Format (STS)](https://huggingface.co/docs/hub/session-traces-format) · harness : `gaia-opal`

### Fichiers

| Fichier | Rôle |
|---------|------|
| `modules/gaia_trace_export.py` | Export + anonymisation |
| `scripts/export_agent_trace.py` | CLI |
| `config/agent_trace_filters.json` | Filtres tous datasets (machine-readable) |

### Commandes

```bat
python scripts/export_agent_trace.py --demo
python scripts/export_agent_trace.py --from-json cycle_result.json
python scripts/export_agent_trace.py --show-filters
```

### Jalons L5

| # | Étape | Critère |
|---|-------|---------|
| L5.1 | Export cycle Autopilot | `--demo` → JSONL STS valide |
| L5.2 | Hook post-tick `agent_loop` | `trace_export_enabled` |
| L5.3 | PR trace-commons | 10+ sessions Gaia anonymisées |
| L5.4 | Bench replay P1 | Hermes + real-pi + ISETrace |
| L5.5 | Bench Trust=0 | instrumental-choices + MCPHunt |

---

## 12. Lacunes (opportunité Gaia)

Aucun dataset trending ne couvre :

- Trust=0 (confirmation UI, HMAC)
- Réseau Windows (`netsh`, RJ45)
- Courriel Graph M365
- Domotique / Maison
- Français
- Cluster 2 nœuds Ollama
- PyQt6 UI native

→ Dataset cible : **`gaia-opal/agent-traces`** sur HF.

---

## 13. Liens

| Document | Contenu |
|----------|---------|
| `FEUILLE-DE-ROUTE.md` | Tâche **L5** |
| `config/agent_trace_filters.json` | Filtres + mapping apps |
| `docs/V2-LLM-PIPELINES.md` | LiteLLM / SFT |
| `skills/pi-harness/SKILL.md` | Pi harness (proche real-pi) |
