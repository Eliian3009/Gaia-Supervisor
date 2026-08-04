# Boucle benchmark — Gaia-Opal

**Généré :** 2026-08-04 22:51 UTC  
**Script :** `scripts/benchmark_loop.py`  
**Verdict :** ✅ OK  

## 1. Relecture (`review_loop.py`)

```
Rapport écrit : /workspace/REVIEW-BOUCLE-latest.md
```

**Exit:** 0 — voir aussi `REVIEW-BOUCLE-latest.md`

## 2. Benchmark fonctionnel (`bench_features.py`)

- PASS: **19** · FAIL: **0** · SKIP: **5** · ~1196 ms

```
ad/apply                           2.6 ms  loaded_chars=10107 apply_passthrough=True
[PASS] wifi_scan SIM                                    0.0 ms  backend=sim nets=4
[PASS] wifi force sans jeton → bloqué                   0.2 ms  code=needs_confirm_token
[PASS] wifi Windows échec ≠ SIM                         0.0 ms  code=wifi_windows_failed
[PASS] bt_scan SIM                                      0.0 ms  backend=sim n=5
[PASS] bt_pair déjà appairé → confirm                   0.0 ms  addr=11:22:33:44:55:01 code=needs_confirm needs=True
[PASS] mail.draft + extract_id                          0.0 ms  draft_id=draft_1785883908538
[PASS] mail.confirm_send sans jeton → bloqué            0.0 ms  code=needs_confirm_token
[PASS] mail.confirm_send + jeton (no SMTP)              0.1 ms  err=non configure
[PASS] confirm_tokens single-use                        0.0 ms  first=True reuse=False
[SKIP] call_tool(os.getcwd) refusé                      0.0 ms  PyQt6 absent
[SKIP] Terminal bloque confirm_send                     0.0 ms  PyQt6 absent
[SKIP] Terminal bloque wifi force                       0.0 ms  PyQt6 absent
[PASS] agent_loop.GaiaAgentLoop                         0.0 ms  role=head
[PASS] openship list + deploy bloqué                    0.1 ms  list_ok=True deploy_code=trust_blocked
[PASS] crg.build_or_update                              8.3 ms  nodes=217
[PASS] worldmonitor brief + anti-traversal              0.3 ms  brief_ok=True trav=bad_args
[PASS] omniroute.route                               1003.9 ms  route=sim len=27
[PASS] autopilot trust loop                             0.5 ms  allow_in_loop=True
[SKIP] build_all AppSpec panels                         0.0 ms  PyQt6 absent
[SKIP] GaiaOpalWindow                                   0.0 ms  PyQt6 absent
[PASS] oauth refuse plaintext                           0.3 ms  refuse plaintext OK

=== RESULTAT : 19/24 PASS  (0 FAIL, 5 SKIP)  (1196 ms total) ===
JSON → /tmp/bench_features.json
Verdict : fonctionnalités SIM OK
```

## 3. Micro-benchmark (`bench_opal_micro.py`)

**Exit:** 0

```
=== Gaia-Opal micro-benchmark (offline / SIM) ===
base=/workspace  python=3.12.3

cold_imports_core                 med=49.9 ms  mean=49.9 ms  min=49.9  max=49.9  [once]
integrations.status x20           med=0.0 ms  mean=0.0 ms  min=0.0  max=0.0  [count=10]
skills.list x10                   med=1.0 ms  mean=1.0 ms  min=1.0  max=1.4  [skills=19]
apps.list_apps x50                med=0.0 ms  mean=0.0 ms  min=0.0  max=0.0  [apps=21]
ToolRegistry.scan_all x3          med=10.2 ms  mean=52.7 ms  min=9.7  max=138.1  [tools=236]
ruview.presence_sim x20           med=0.0 ms  mean=0.0 ms  min=0.0  max=0.0  [SIM]
worldmonitor.brief x20            med=0.2 ms  mean=0.3 ms  min=0.2  max=0.7  [SIM]
crg.build_or_update x5            med=7.8 ms  mean=7.9 ms  min=7.7  max=8.2  [SIM inventory]
omniroute.route x5                med=1003.4 ms  mean=1003.4 ms  min=1002.9  max=1004.1  [Ollama-or-SIM]
openship.list x20                 med=0.0 ms  mean=0.0 ms  min=0.0  max=0.1  [SIM]
autopilot.enable+allow+reset x30  med=0.2 ms  mean=0.2 ms  min=0.2  max=0.2  [contextvars]
agent_loop.tick x5                med=1004.2 ms  mean=1004.4 ms  min=1003.9  max=1005.1  [sim_success path]
QApplication                      med=0.0 ms  mean=0.0 ms  min=0.0  max=0.0  [SKIP PyQt6 absent]
build_all_panels x3               med=0.0 ms  mean=0.0 ms  min=0.0  max=0.0  [SKIP PyQt6 absent]
GaiaOpalWindow ctor               med=0.0 ms  mean=0.0 ms  min=0.0  max=0.0  [SKIP PyQt6 absent]

BUDGET OK (soft thresholds)
```

## 4. Tests unitaires

| Fichier | Résultat |
|---------|----------|

| `tests/test_network_bt_sim.py` | PASS  |

| `tests/test_opal_plan.py` | PASS  |

| `tests/test_review_fixes.py` | PASS  |

| `tests/test_loop2_regressions.py` | SKIP  |

| `tests/test_skills_agent.py` | PASS  |

| `tests/test_apps_smoke.py` | SKIP  |


## Prochaine itération

1. Corriger les FAIL (pas les SKIP PyQt6 sur Linux)
2. `python scripts/benchmark_loop.py`
3. Windows : `Lancer-Tests-GUI.bat` pour valider les 21 panneaux
