# PHASE-CORRECTION — rapport

*Généré 2026-08-06 17:50 UTC · durée totale 20.1s*

## ✅ phase0 — Stabilisation (v1.2.1)
**Agent :** `stabilisation` · **Échecs :** 0

| Step | Kind | Status | s |
|------|------|--------|---|
| review | review | PASS | 0.33 |
| benchmark |  | SKIP |  |
| apps_smoke | pytest | PASS | 0.43 |
| modules_validation | pytest | PASS | 2.91 |
| companion_vibes | pytest | PASS | 0.15 |
| oauth | pytest | PASS | 0.26 |
| manifest | script | PASS | 2.4 |

## ❌ phase1 — Réel & matériel (v1.3)
**Agent :** `materiel` · **Échecs :** 1

| Step | Kind | Status | s |
|------|------|--------|---|
| network_bt | pytest | PASS | 0.16 |
| integrations | script | FAIL | 1.16 |
| loop2 | pytest | PASS | 1.44 |
| autopilot_e2e |  | SKIP |  |
| bench_features | script | PASS | 1.27 |

<details><summary>Échec — integrations</summary>

```
FAIL (1.2s)
Traceback (most recent call last):
  File "/workspace/test_integrations_smoke.py", line 85, in <module>
    raise SystemExit(main())
                     ^^^^^^
  File "/workspace/test_integrations_smoke.py", line 56, in main
    assert routed.get("ok") and (routed.get("response") or "").strip(), routed
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: {'ok': False, 'error': 'Ollama indisponible — pas de réponse SIM', 'code': 'ollama_unavailable'}
```
</details>

## ✅ phase2 — Cloud opt-in HF Spaces (v2.0-L6)
**Agent :** `hf_spaces` · **Échecs :** 0

| Step | Kind | Status | s |
|------|------|--------|---|
| hf_bridge | pytest | PASS | 0.14 |
| hf_tools | pytest | PASS | 0.14 |
| hf_stack | script | PASS | 0.02 |
| manifest_hf | pytest | PASS | 0.4 |

## ✅ phase3 — LLM & mémoire (v2.0-2.1)
**Agent :** `llm_memoire` · **Échecs :** 0

| Step | Kind | Status | s |
|------|------|--------|---|
| v2_skeleton | pytest | PASS | 0.14 |
| task_canvas | pytest | PASS | 0.14 |
| skills | pytest | PASS | 0.39 |
| nl_intents | pytest | PASS | 0.44 |
| trace_export |  | SKIP |  |

## ✅ phase4 — Compagnon vivant (v2.2)
**Agent :** `compagnon` · **Échecs :** 0

| Step | Kind | Status | s |
|------|------|--------|---|
| companion | pytest | PASS | 0.14 |
| ui_mode | pytest | PASS | 0.15 |
| friendly | pytest | PASS | 0.15 |
| capture_tuto | screenshot | PASS | 2.72 |
| capture_all | screenshot | PASS | 3.48 |

## ✅ phase5 — Entreprise & Trust (v2.5)
**Agent :** `entreprise` · **Échecs :** 0

| Step | Kind | Status | s |
|------|------|--------|---|
| review_fixes | pytest | PASS | 0.41 |
| opal_plan | pytest | PASS | 0.47 |
| oauth_ent | pytest | PASS | 0.26 |
| models |  | SKIP |  |

---
**Total échecs : 1**

Captures : `docs/validation/screenshots/index.html`

Relancer : `python scripts/phase_correction_runner.py --all --screenshots`