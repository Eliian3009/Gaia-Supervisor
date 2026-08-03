---
name: pi-harness
description: Pi-style coding harness — use allowlisted ToolRegistry tools like read/write/edit equivalents. Prefer skills match then local tools. Never arbitrary shell.
---

# Pi harness (Gaia)

Inspired by badlogic/pi-mono coding agent (minimal tools + skills).

## Tools mapping (Gaia)

| Pi | Gaia |
|----|------|
| read | files / RAG tools, `code_review_graph_*` context |
| write/edit | allowlisted module tools only via ToolRegistry |
| bash | **forbidden** arbitrary — Terminal allowlist only |

## Workflow

1. Match a skill (`skills_match`).
2. Query code graph blast radius if reviewing.
3. Act via ToolRegistry names only.
4. Verify with `auto_eval` / agent-formula budgets when Autopilot runs.

## Trust

Manual Trust=0 unless Autopilot policy=autonomous is ON for the loop path.
