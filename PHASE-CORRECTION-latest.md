# PHASE-CORRECTION — rapport

*Généré 2026-08-10 17:27 UTC · durée totale 59.9s*

## ✅ phase0 — Stabilisation (v1.2.1)
**Agent :** `stabilisation` · **Échecs :** 0

| Step | Kind | Status | s |
|------|------|--------|---|
| review | review | PASS | 0.97 |
| benchmark | benchmark | SKIP | 21.2 |
| apps_smoke | pytest | PASS | 1.25 |
| modules_validation | pytest | PASS | 4.22 |
| companion_vibes | pytest | PASS | 0.42 |
| oauth | pytest | PASS | 0.83 |
| manifest | script | PASS | 5.07 |

## ✅ phase1 — Réel & matériel (v1.3)
**Agent :** `materiel` · **Échecs :** 0

| Step | Kind | Status | s |
|------|------|--------|---|
| network_bt | pytest | PASS | 0.46 |
| integrations | script | SKIP | 0.14 |
| loop2 | pytest | PASS | 2.23 |
| autopilot_e2e | script | SKIP | 0.16 |
| bench_features | script | PASS | 2.0 |

## ✅ phase2 — Cloud opt-in HF Spaces (v2.0-L6)
**Agent :** `hf_spaces` · **Échecs :** 0

| Step | Kind | Status | s |
|------|------|--------|---|
| hf_bridge | pytest | PASS | 0.43 |
| hf_tools | pytest | PASS | 0.42 |
| hf_stack | script | PASS | 0.1 |
| manifest_hf | pytest | PASS | 1.19 |

## ✅ phase3 — LLM & mémoire (v2.0-2.1)
**Agent :** `llm_memoire` · **Échecs :** 0

| Step | Kind | Status | s |
|------|------|--------|---|
| v2_skeleton | pytest | PASS | 0.43 |
| task_canvas | pytest | PASS | 0.43 |
| skills | pytest | PASS | 1.19 |
| nl_intents | pytest | PASS | 1.24 |
| trace_export | pytest | PASS | 0.43 |

## ✅ phase4 — Compagnon vivant (v2.2)
**Agent :** `compagnon` · **Échecs :** 0

| Step | Kind | Status | s |
|------|------|--------|---|
| companion | pytest | PASS | 0.43 |
| ui_mode | pytest | PASS | 0.43 |
| friendly | pytest | PASS | 0.42 |
| capture_tuto | screenshot | PASS | 2.8 |
| capture_all | screenshot | PASS | 4.16 |

## ✅ phase5 — Entreprise & Trust (v2.5)
**Agent :** `entreprise` · **Échecs :** 0

| Step | Kind | Status | s |
|------|------|--------|---|
| review_fixes | pytest | PASS | 1.16 |
| opal_plan | pytest | PASS | 4.23 |
| oauth_ent | pytest | PASS | 0.82 |
| models | pytest | PASS | 0.61 |

---
**Total échecs : 0**

Captures : `docs/validation/screenshots/index.html`

Relancer : `python scripts/phase_correction_runner.py --all --screenshots`