# État du projet — Gaia-Supervisor / Gaia-Opal

Source de vérité **version** : fichier `VERSION` (`1.0_Final`).  
Le README marketing mentionne aussi `v11.0.0` (34 apps, thème cuivre) — ce n’est **pas** la valeur de `VERSION` / `pyproject.toml`. Non fusionné.

Dernière vérif chiffrée : `TEST_LOG.md` (2026-09-11).

## Produit

Compagnon IA local **offline-first** (PyQt6 + Ollama), Trust=0.  
Audience : usage familial / bureau Windows (cible principale) ; développement Linux possible.

## Architecture (lue dans le code, pas « features validées »)

1. `gaia_opal_run.py` → `os.py native` → `gaia_opal.py` (`GaiaOpalWindow`) → `apps/registry.py` (**34 apps**)
2. Kernel `kernel/` + `ToolRegistry` (`call_tool`)
3. Web `supervisor.py` **opt-in** `GAIA_ALLOW_WEB=1`
4. Bridge Rust optionnel `modules/gaia_ffi.py` (DLL/SO `gaia_network`) — **non chargé** si `GAIA_TEST_MODE=1`

## Comment lancer / tester (commandes réellement exécutées)

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt pytest pytest-qt pytest-timeout
QT_QPA_PLATFORM=offscreen .venv/bin/python -m tests.test_imports
QT_QPA_PLATFORM=offscreen GAIA_SIM=1 GAIA_TEST_MODE=1 \
  .venv/bin/python -m pytest tests/ -q --tb=line -m "not slow and not network" --timeout=25
python os.py native    # boot kernel observé ; UI interactive non validée ici
python os.py audit     # 17 failures structurelles (exit 1)
```

## Santé (validé vs non validé)

### Validé

- Smoke imports 4/4 (cadquery SKIP)
- `compileall` des paquets principaux
- Pytest CI-like : **817 passed** / 15 skipped / 37 deselected
- Boot `os.py native` jusqu’à `state=running` (7 services)
- Classe `GaiaOpalWindow` importable

### Cassé / encore rouge (24 tests, non « inventés »)

- GUI expert : `agent_rail` / `module_bar` absents de `GaiaExpertShell`
- Skins : icônes `chat-first` manquantes ; timeouts stylesheet smoke UI
- Plugins : pas de `plugins/meteo_plugin.py` ; `plugins_dir introuvable`
- `security_audit` : API actuelle (`run_audit`) ≠ tests V157 (`audit`, `_git_files`)
- Transport presets : `GaiaTransport(..., node_name=)` n’existe pas
- Qdrant défaut `enabled=False` (`test_v2_skeleton`)
- Gaialyzer : 17 failures naming skills

### Non testé / non validé

- UI manuelle, chat Ollama, RAG live, pentest réel
- PyInstaller (`pyinstaller` absent)
- `cargo test` Rust (crates `axum` absents offline)
- Windows DLL `gaia_network`, scripts PowerShell / Git bash
- Serveur web `supervisor.py` avec `GAIA_ALLOW_WEB=1`

## Docs absentes vs liées

Manquants à la racine alors que cités : `AGENTS.md`, `CONVENTIONS.md`, `DEV.md`, `LANCER.md`, `CHANGELOG.md`, `README.en.md`.  
`CONTRIBUTING.md` rétabli. `docs/TESTS.md` pointe vers `tests/` (plus `_archive/tests/`).
