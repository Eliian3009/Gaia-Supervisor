# Boucle benchmark — Gaia-Opal

**Généré :** 2026-08-10 17:28 UTC  
**Script :** `scripts/benchmark_loop.py`  
**Verdict :** ❌ ÉCHECS  

## 1. Relecture (`review_loop.py`)

```
Rapport écrit : /workspace/REVIEW-BOUCLE-latest.md
```

**Exit:** 0 — voir aussi `REVIEW-BOUCLE-latest.md`

## 2. Benchmark fonctionnel (`bench_features.py`)

- PASS: **26** · FAIL: **0** · SKIP: **0** · ~3549 ms

```
rminal bloque confirm_send                     9.9 ms  {
  "ok": false,
  "error": "trust=0 — pas de shell/mail/wif
[PASS] Terminal bloque wifi force                       2.1 ms  {
  "ok": false,
  "error": "trust=0 — pas de shell/mail/wif
[PASS] agent_loop.GaiaAgentLoop                         0.2 ms  role=head
[PASS] openship list + deploy bloqué                    0.1 ms  list_ok=True deploy_code=trust_blocked
[PASS] crg.build_or_update                             13.3 ms  nodes=368
[PASS] worldmonitor brief + anti-traversal              0.4 ms  brief_ok=True code=None trav=bad_args
[PASS] omniroute.route                               1007.3 ms  ollama_unavailable (pas de fallback SIM)
[PASS] autopilot trust loop                             0.6 ms  allow_in_loop=True
[PASS] build_all AppSpec panels                       118.8 ms  built=24/24
[Gaia-Opal] switch chat: 4.6 ms
[PASS] GaiaOpalWindow                                1648.4 ms  panels=24
[PASS] oauth refuse plaintext                           0.2 ms  refuse plaintext OK
[PASS] graph sendMail bloqué sans OAuth                 0.0 ms  code=graph_disabled
[PASS] graph list_messages bloqué sans OAuth            0.0 ms  code=graph_disabled

=== RESULTAT : 26/26 PASS  (0 FAIL, 0 SKIP)  (3549 ms total) ===
JSON → /tmp/bench_features.json
Verdict : fonctionnalités réelles OK
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
```

## 3. Micro-benchmark (`bench_opal_micro.py`)

**Exit:** 0

```

This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
This plugin does not support propagateSizeHints()
```

## 4. Tests unitaires

| Fichier | Résultat |
|---------|----------|

| `tests/test_network_bt_sim.py` | PASS  |

| `tests/test_opal_plan.py` | PASS  |

| `tests/test_review_fixes.py` | PASS  |

| `tests/test_loop2_regressions.py` | PASS  |

| `tests/test_skills_agent.py` | PASS  |

| `tests/test_skills_jarvis.py` | PASS  |

| `tests/test_gaia_trace_export.py` | PASS  |

| `tests/test_hf_spaces_bridge.py` | PASS  |

| `tests/test_hf_spaces_tools.py` | PASS  |

| `tests/test_task_canvas.py` | PASS  |

| `tests/test_apps_smoke.py` | FAIL  |


## Prochaine itération

1. Corriger les FAIL (pas les SKIP PyQt6 sur Linux)
2. `python scripts/benchmark_loop.py`
3. Windows : `Lancer-Tests-GUI.bat` pour valider les 21 panneaux
