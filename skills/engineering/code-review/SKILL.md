---
name: code-review
description: Structural code review with blast-radius focus. Prefer code-review-graph before reading whole trees.
---

# code-review

1. Call `code_review_graph` build/update if available (SIM ok).
2. Get impact radius of changed files.
3. Review risk-scored functions and missing tests.
4. Report findings action-first (compatible with i-have-adhd).
