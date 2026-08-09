# Boucle benchmark — Gaia-Opal

**Généré :** 2026-08-05 17:36 UTC  
**Script :** `scripts/benchmark_loop.py`  
**Verdict :** ✅ OK  

## 1. Relecture (`review_loop.py`)

```
Rapport écrit : /workspace/REVIEW-BOUCLE-latest.md
```

**Exit:** 0 — voir aussi `REVIEW-BOUCLE-latest.md`

## 2. Benchmark fonctionnel (`bench_features.py`)

- PASS: **21** · FAIL: **0** · SKIP: **5** · ~1283 ms

```
loqué                   0.2 ms  code=needs_confirm_token
[PASS] wifi Windows échec ≠ SIM                         0.0 ms  code=wifi_windows_failed
[PASS] bt_scan réel                                     0.0 ms  code=backend_unavailable
[PASS] bt_pair déjà appairé → confirm                   0.0 ms  code=backend_unavailable
[PASS] mail.draft + extract_id                          0.0 ms  draft_id=draft_1785951399008
[PASS] mail.confirm_send sans jeton → bloqué            0.0 ms  code=needs_confirm_token
[PASS] mail.confirm_send + jeton (no SMTP)              0.1 ms  err=non configure
[PASS] confirm_tokens single-use                        0.0 ms  first=True reuse=False
[SKIP] call_tool(os.getcwd) refusé                      0.0 ms  PyQt6 absent
[SKIP] Terminal bloque confirm_send                     0.0 ms  PyQt6 absent
[SKIP] Terminal bloque wifi force                       0.0 ms  PyQt6 absent
[PASS] agent_loop.GaiaAgentLoop                         0.0 ms  role=head
[PASS] openship list + deploy bloqué                    0.1 ms  list_ok=True deploy_code=trust_blocked
[PASS] crg.build_or_update                             10.4 ms  nodes=246
[PASS] worldmonitor brief + anti-traversal              0.2 ms  brief_ok=False code=feed_unavailable trav=bad_args
[PASS] omniroute.route                               1005.1 ms  ollama_unavailable (pas de fallback SIM)
[PASS] autopilot trust loop                             0.7 ms  allow_in_loop=True
[SKIP] build_all AppSpec panels                         0.0 ms  PyQt6 absent
[SKIP] GaiaOpalWindow                                   0.0 ms  PyQt6 absent
[PASS] oauth refuse plaintext                           1.1 ms  refuse plaintext OK
[PASS] graph sendMail bloqué sans OAuth                 0.4 ms  code=graph_disabled
[PASS] graph list_messages bloqué sans OAuth            0.0 ms  code=graph_disabled

=== RESULTAT : 21/26 PASS  (0 FAIL, 5 SKIP)  (1283 ms total) ===
JSON → /tmp/bench_features.json
Verdict : fonctionnalités réelles OK
```

## 4. Tests unitaires

| Fichier | Résultat |
|---------|----------|

| `tests/test_network_bt_sim.py` | PASS  |

| `tests/test_opal_plan.py` | PASS  |

| `tests/test_review_fixes.py` | PASS  |

| `tests/test_loop2_regressions.py` | SKIP  |

| `tests/test_skills_agent.py` | PASS  |

| `tests/test_skills_jarvis.py` | PASS  |

| `tests/test_gaia_trace_export.py` | PASS  |

| `tests/test_hf_spaces_bridge.py` | PASS  |

| `tests/test_hf_spaces_tools.py` | PASS  |

| `tests/test_task_canvas.py` | PASS  |

| `tests/test_apps_smoke.py` | SKIP  |


## Prochaine itération

1. Corriger les FAIL (pas les SKIP PyQt6 sur Linux)
2. `python scripts/benchmark_loop.py`
3. Windows : `Lancer-Tests-GUI.bat` pour valider les 21 panneaux
