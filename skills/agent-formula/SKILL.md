---
name: agent-formula
description: Agent = LLM + Context + Tools (bojieli/ai-agent-book). Use for O-R-A-V planning, token budgets, and harness engineering.
---

# Agent formula

From bojieli/ai-agent-book: **Agent = LLM + Context + Tools**.

## Gaia wiring

1. **LLM** — Ollama local via `gaia_common.ollama_chat` / `omniroute_local` / `litellm_pipeline` (offline).
2. **Context** — observations, RAG (`vector_store` / memory), skills body, code-review-graph impact.
3. **Tools** — ToolRegistry + bridges; Autopilot may bypass Trust=0 confirms on the loop path only.

## Cycle

Observe → Reason (plan JSON) → Act → Verify (`auto_eval`) — see `modules/agent_loop.py`.

## Budget

Respect `energy_autonomy` token windows; escalate to human on REJECT/ESCALATE.
