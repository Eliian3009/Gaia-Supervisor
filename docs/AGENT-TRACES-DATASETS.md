# Datasets HF agent-traces — compléments Gaia-Opal

*Planifié v2.0 · filtres : `config/agent_trace_filters.json` · export : `modules/gaia_trace_export.py`*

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

## 2. Datasets trending — priorité Gaia

| Priorité | Dataset HF | Taille | Usage Gaia |
|----------|------------|--------|------------|
| **P1** | [trace-commons/agent-traces](https://huggingface.co/datasets/trace-commons/agent-traces) | ~4,6k sessions | Patterns Pi/skills · **donner** traces Gaia |
| **P1** | [valiere/ISETrace](https://huggingface.co/datasets/valiere/ISETrace) | 23k traj. | SFT tool-use + récupération erreur |
| **P2** | [open-thoughts/AgentTrove](https://huggingface.co/datasets/open-thoughts/AgentTrove) | 1,7M lignes | SFT shell/code filtré |
| **P2** | [semianalysisai/cc-traces-weka-with-subagents](https://huggingface.co/datasets/semianalysisai/cc-traces-weka-with-subagents-052726) | 472 sessions | Fleet / MCP subagents |
| **P3** | [pagarsky/agent-trace](https://huggingface.co/datasets/pagarsky/agent-trace) | 1,4k | Schéma télémétrie Santé |
| **P3** | [Exgentic/agent-llm-traces-v2](https://huggingface.co/datasets/Exgentic/agent-llm-traces-v2) | 10k | Replay benchmarks agent |

---

## 3. AgentTrove — sources filtrées pour Gaia

Dataset : `open-thoughts/AgentTrove` · colonne filtre : `original_source` · préférer `reward == 1.0`.

### P1 — Terminal, automation, code repair (Gaia Terminal · Code Graph · Autopilot)

| `original_source` | Apps / modules Gaia |
|-------------------|---------------------|
| `nl2bash` | Terminal, `agent_loop` |
| `bash textbook` | Terminal |
| `staqc` | Terminal, stack shell |
| `taskmaster` | Autopilot, objectifs multi-étapes |
| `freelancer` | Autopilot, tâches longues |
| `r2egym` | Code Graph, repair |
| `swesmith` | Code Graph, Deploy (SIM) |
| `SWEGym` | Code Graph |
| `defects 4j` | Code Graph, tests |
| `Inferred Bugs` | Code Graph |
| `a1_repo_scaffold` | Deploy, Fichiers |
| `multifile composition` | Code Graph, Fichiers |
| `exp_rpt` | Terminal (bash, junit, pytest, csharp) |

**Exemple chargement HF :**

```python
from datasets import load_dataset

ds = load_dataset("open-thoughts/AgentTrove", split="train")
p1 = {"nl2bash", "bash textbook", "staqc", "taskmaster", "freelancer",
      "r2egym", "swesmith", "SWEGym", "defects 4j", "Inferred Bugs",
      "a1_repo_scaffold", "multifile composition", "exp_rpt"}
subset = ds.filter(lambda r: r["original_source"] in p1 and r.get("reward") == 1.0)
```

### P2 — Récupération erreur, Q&A technique

| `original_source` | Usage |
|-------------------|-------|
| `stack_exchange` | Diagnostic (Santé, Terminal) — filtrer unix/superuser |
| `neulab` | Patterns agent génériques |
| `Glaive Code Assistant` | Skills engineering |
| `MagiCoder Evol Instruct` | Skills |
| `exp_rle` | Récupération après échec (agent_loop verify) |

### Skip — hors scope Gaia

`codeforces`, `code_contests`, `gsm8k`, `math`, `puzzles`, `Qasper`, `WikiTable Format Conversion`, `Nemotron Prism`, `Self-Instruct Naive`, `exp_tas` (sweeps hyperparams), `unknown`, `mix_v2_h2_language_balanced`

---

## 4. ISETrace — domaines filtrés

Dataset : `valiere/ISETrace` · config `trajectories` · 10 domaines × 16 outils.

### P1 — Aligné ToolRegistry Gaia

| Domaine ISETrace | Gaia |
|------------------|------|
| **File-IO** | App Fichiers, RAG |
| **Code-Runtime** | Terminal, Code Graph |
| **Automation-Flow** | Autopilot |
| **Agent-Memory** | `memory_store`, Qdrant v2.0 |
| **System-Infrastructure** | Santé, cluster, Réseau |

### P2 — Partiel

| Domaine | Gaia |
|---------|------|
| **Comms-Social** | Courriel, ntfy (patterns, pas données M365) |
| **Source-Chain** | GitHub, Code Graph |
| **Web-Extraction** | World (SIM) |

### Skip

**Multimedia** (Voix/Vision ont leurs modules), **Intelligence-Core** (trop générique).

**Chargement :**

```python
from datasets import load_dataset

traj = load_dataset("valiere/ISETrace", name="trajectories", split="train")
p1_domains = {"File-IO", "Code-Runtime", "Automation-Flow", "Agent-Memory", "System-Infrastructure"}

def domain_ok(row):
    domains = (row.get("metadata") or {}).get("domains") or []
    names = {d.get("name", d) if isinstance(d, dict) else str(d) for d in domains}
    return bool(names & p1_domains)

subset = traj.filter(domain_ok)
```

**Complexité :** préférer `medium` et `complex` (filtre `intents` config).

**Limite :** Linux/macOS uniquement — pas Windows ni Trust=0.

---

## 5. Export Gaia → trace-commons (tâche L5)

### Format

[Session Trace Simple Format (STS)](https://huggingface.co/docs/hub/session-traces-format) · harness : `gaia-opal`

### Module

| Fichier | Rôle |
|---------|------|
| `modules/gaia_trace_export.py` | Export + anonymisation |
| `scripts/export_agent_trace.py` | CLI |
| `config/agent_trace_filters.json` | Filtres AgentTrove / ISETrace |

### Commandes

```bat
python scripts/export_agent_trace.py --demo
python scripts/export_agent_trace.py --from-json cycle_result.json
python scripts/export_agent_trace.py --show-filters
```

Sortie : `D:\Gaia\traces\export\<session_id>.jsonl`

### Anonymisation (Trust=0)

- Emails, tokens, `client_id`, HMAC
- Chemins `D:\Gaia\…` → redacted
- IPs cluster `10.0.0.x` → `<CLUSTER_IP>`
- **Revue manuelle** avant upload HF ou PR trace-commons

### Jalons L5

| # | Étape | Critère |
|---|-------|---------|
| L5.1 | Export cycle Autopilot | `--demo` → JSONL valide STS |
| L5.2 | Hook post-tick `agent_loop` | opt-in `gaia.json: trace_export_enabled` |
| L5.3 | PR trace-commons | 10+ sessions Gaia anonymisées |
| L5.4 | Bench replay | Comparer succès avant/après SFT filtré |

---

## 6. Lacunes (opportunité Gaia)

Aucun dataset trending ne couvre :

- Trust=0 (confirmation UI)
- Réseau Windows (`netsh`, RJ45)
- Courriel Graph M365
- Domotique / Maison
- Français
- Cluster 2 nœuds Ollama

→ Dataset cible futur : **`gaia-opal/agent-traces`** sur HF.

---

## 7. Liens

| Document | Contenu |
|----------|---------|
| `FEUILLE-DE-ROUTE.md` | Tâche **L5** |
| `docs/V2-LLM-PIPELINES.md` | LiteLLM / SFT |
| `docs/LOCALAI-BACKEND.md` | Backend inférence |
| `skills/pi-harness/SKILL.md` | Intégration Pi (proche trace-commons) |
