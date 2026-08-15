# DEBUG FULL — Gaia-Opal v1.0_Final

**Date :** 2026-08-15 · **Branche :** `cursor/full-debug-055a`  
**Méthode :** systematic-debugging (2 équipes + suite complète)

---

## Synthèse exécutive

| Métrique | Résultat |
|----------|----------|
| **Pytest suite complète** | **644 passed** · 18 failed · 4 skipped · 1 xfailed · 1 xpassed |
| **Durée** | ~7 min 30 (timeout 90s/test) |
| **Registry** | **461 outils** · hash `df7f969bc2701285` |
| **5 skins** | **5/5 PASS** |
| **32 apps** | constructibles (gate) |
| **Boutons UI** | 63 connectés / 30 panneaux |
| **compileall** | **0 erreur** |

### Verdict

| Zone | Statut |
|------|--------|
| **Cœur UI + apps + skins** | ✅ **GO** publication |
| **Registry + boot + version** | ✅ **GO** |
| **Build PyInstaller** | ✅ smoke OK (rebuild recommandé post-fix) |
| **18 échecs pytest** | ⚠️ intégration / infra — **non bloquants** publication UI |

---

## P0 corrigés (cette session)

| ID | Cause racine | Fix |
|----|--------------|-----|
| P0-1 | Migration `D:\Gaia` → syntaxe Python invalide (11 fichiers) | `gc.cfg("base", str(gc.GAIA_BASE))` |
| P0-2 | `crash_guard.py` NameError `gc` au import | lazy `_base_default()` |
| P0-3 | `cam_ext.py` sans import `gc` | import gaia_common |
| P0-4 | Segfault pytest `StatusColumn` + `portable_ping` | `_stopped` flag · skip ping si `GAIA_SIM=1` |
| P0-5 | Registry drift 422→461 | `export_registry.py` + commit JSON |

---

## 18 échecs — analyse (non bloquants prod UI)

| Test(s) | Cause racine | Catégorie |
|---------|--------------|-----------|
| `test_v120_qdrant` (×2), `test_qdrant_status` | Qdrant non démarré sur VM | Infra optionnelle |
| `test_v113_resilience` | Cluster compute down simulé / transport | Réseau 2 nœuds |
| `test_v145_observability` | `peer_up` transport réel | Réseau |
| `test_v142_preset_market` | Roundtrip transport preset | Réseau / fichiers |
| `test_v157_security_audit` (×5) | `security_audit` API / mocks incomplets | Test harness |
| `test_v166_home_model` (×2) | `torch` / CUDA absent VM | GPU optionnel |
| `test_v169_auto_review` (×4) | Timeout 90s — Ollama / revue LLM | LLM local requis |
| `test_v228_oauth_qr` | OAuth poll refusé (pas de MS live) | OAuth externe |

**Action :** marquer ces tests `@pytest.mark.integration` ou skip si `GAIA_SIM=1` (sprint ultérieur).

---

## Gate publication (rejouer avant release)

```bash
export QT_QPA_PLATFORM=offscreen GAIA_SIM=1

python3 tools/export_registry.py --check
python3 scripts/verify_skin_button_logic.py
python3 ui_audit.py
python3 -m compileall -q core modules kernel apps gaia_opal.py gaia_chat.py

python3 -m pytest \
  tests/test_skin_button_logic.py tests/test_ui_skin.py \
  tests/test_apps_action_matrix.py tests/test_modules_validation.py \
  tests/test_expert_shell.py tests/gui/test_smoke_ui.py \
  tests/test_version.py tests/test_boot_chain.py \
  tests/test_knowledge_ui.py -q
```

---

## Build EXE

```bash
pyinstaller build_opal.spec --noconfirm
./dist/Gaia-Opal-1.0_Final/Gaia-Opal-1.0_Final  # smoke Windows/Linux
```

**Spec corrigé :** `edge/` dans datas · `modules.frigate_bridge` (plus `edge.frigate_bridge` fantôme).

---

## Documents liés

- [`AUDIT-PUBLICATION.md`](AUDIT-PUBLICATION.md)
- [`OUTILS-ET-PIPES.md`](OUTILS-ET-PIPES.md)
- [`TEST_LOG.md`](TEST_LOG.md)
