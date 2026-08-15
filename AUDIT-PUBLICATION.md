# AUDIT PUBLICATION — Gaia-Opal v1.0_Final

**Date :** 2026-08-15 · **Superviseur :** agent Cursor (systematic-debugging)  
**Équipes :** A (UI/UX) · B (Tools/Backend)  
**Commit audit :** `cursor/systematic-audit-055a`

---

## Verdict publication

| Critère | Statut | Preuve |
|---------|--------|--------|
| 32 apps constructibles | ✅ PASS | Team A — 32/32 `build_panel()` OK |
| 5 skins UI | ✅ PASS | `verify_skin_button_logic.py` 5/5 |
| Matrice actions apps | ✅ PASS | `test_apps_action_matrix.py` 3/3 |
| Modules + contrats UI | ✅ PASS | `test_modules_validation.py` 5/5 |
| Registry stable | ✅ PASS | 422 outils · hash `cdc441dbf995cae8` |
| Build PyInstaller | ✅ PASS | boot kernel + UI (Team B) |
| Boutons connectés | ✅ PASS | `ui_audit.py` — 63 connectés / 30 panneaux |

### Publication 100 % ?

**Linux / dev / CI : OUI** — gate tests PASS, UI cohérente, registry aligné.

**Windows EXE production : CONDITIONNEL** — smoke build OK en VM ; valider sur Mini-PC Windows avec `gaia.json` réel + Ollama.

---

## Équipe A — UI/UX (evidence)

| Test | Résultat |
|------|----------|
| `verify_skin_button_logic.py` | **5/5 PASS** |
| 5 skins `apply_skin_layout` | **OK** tous |
| 32 apps construction | **32/32 OK** |
| Pytest UI (individuel) | **33 passed, 1 skipped** |
| `ui_audit.py` | **63 boutons** · **51 tooltips** · **0 issue critique** |

### Bugs trouvés → corrigés

| ID | Sévérité | Cause racine | Fix |
|----|----------|--------------|-----|
| A1 | P1 | `btn_variant` sans `clicked.connect` | `apps/imagegen/panel.py` |
| A2 | P2 | Escape `\session` invalide | `apps/plugins/panel.py` |
| A3 | P1 | Test `GaiaOpalWindow` sans `stop_timers`/`close` | `tests/test_skin_button_logic.py` |
| A4 | P2 | Segfault fin session pytest (thread StatusColumn) | atténué par A3 ; connu VM |

---

## Équipe B — Tools/Backend (evidence)

| Test | Résultat |
|------|----------|
| `export_registry.py --check` | **PASS** |
| Backend pytest (24 tests) | **24/24 PASS** |
| `OUTILS-ET-PIPES.md` vs registry | **422 = 422** |
| `build_opal.spec` QtSvg + assets | **OK** |
| Dist smoke | **Kernel + UI démarrent** |

### Bugs trouvés → corrigés / clarifiés

| ID | Sévérité | Cause racine | Action |
|----|----------|--------------|--------|
| B1 | P0* | Message log « écrase » trompeur | `kernel/tool.py` — log « désambiguïsation » (`register()` renomme en `module__nom`, pas d'écrasement) |
| B2 | P1 | `gaia.json.example` bundlé comme dossier | `build_opal.spec` → `config/gaia.json.example` |
| B3 | P2 | 13 modules fallback `D:\Gaia` | documenté — hors scope fix massif (utiliser `GAIA_BASE` + `config/gaia.json`) |

\*P0 réévalué : pas d'écrasement silencieux — désambiguïsation active dans `ToolRegistry.register()`.

---

## Gate publication (commande unique)

```bash
QT_QPA_PLATFORM=offscreen GAIA_SIM=1 python3 scripts/verify_skin_button_logic.py
python3 tools/export_registry.py --check
python3 ui_audit.py
QT_QPA_PLATFORM=offscreen GAIA_SIM=1 python3 -m pytest \
  tests/test_skin_button_logic.py tests/test_ui_skin.py tests/test_apps_action_matrix.py \
  tests/test_modules_validation.py tests/test_expert_shell.py tests/gui/test_smoke_ui.py \
  tests/test_version.py tests/test_connexion_tools_mapping.py tests/test_boot_chain.py -q
```

---

## Reste avant release Windows grand public

1. Smoke EXE sur Windows réel (Mini-PC) + `TEST_LOG.md`
2. Copier `config/gaia.json.example` → `%GAIA_BASE%\config\gaia.json`
3. Ollama + modèle `qwen3:14b` disponible localement
4. (P2) Réduire fallbacks `D:\Gaia` dans 13 modules — sprint portabilité

---

## Documents de référence

- [`OUTILS-ET-PIPES.md`](OUTILS-ET-PIPES.md) — outils, direction flux, entrée/sortie
- [`INVENTAIRE-OUTILS.md`](INVENTAIRE-OUTILS.md) — emplacements fichiers
- [`CORRECTIONS-COMPLETES.md`](CORRECTIONS-COMPLETES.md) — historique corrections Hermes
