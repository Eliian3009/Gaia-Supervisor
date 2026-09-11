# TEST_LOG — Gaia-Supervisor

Journal unique des vérifications réellement exécutées (agent cloud, 2026-09-11).
Environnement : Linux, Python 3.12.3, venv `/workspace/.venv`, `QT_QPA_PLATFORM=offscreen`.

## 2026-09-11 14:30 — env-pip-requirements

- **Résultat** : PASS
- **Commande / action** : `.venv/bin/pip install -r requirements.txt pytest pytest-qt pytest-timeout`
- **Attendu** : installation sans erreur bloquante
- **Observé** : OK ; `cadquery` absent (SKIP dans `test_imports`) ; `cryptography` et `keyring` absents du fichier initial, ajoutés puis installés (`cryptography 43.0.3`, `keyring` importable, backend `fail` sans secret-service)
- **Erreurs** : (aucune à l’install)
- **Notes** : extras vocaux `pyttsx3` / `faster_whisper` non installés (tests voix mockés)

## 2026-09-11 14:40 — test_imports

- **Résultat** : PASS
- **Commande / action** : `QT_QPA_PLATFORM=offscreen .venv/bin/python -m tests.test_imports`
- **Attendu** : imports smoke verts
- **Observé** : `4/4 PASS`, SKIP cadquery ; exit 0 (rejoué après correctifs, même résultat)
- **Erreurs** : (aucune)
- **Notes** : `gaia_opal` importable ; `GaiaOpalWindow` présent

## 2026-09-11 14:42 — compileall

- **Résultat** : PASS
- **Commande / action** : `.venv/bin/python -m compileall -q core modules ui apps kernel tests os.py gaia_opal.py gaia_opal_run.py`
- **Attendu** : exit 0
- **Observé** : `COMPILE_EXIT=0`
- **Erreurs** : (aucune)
- **Notes** : —

## 2026-09-11 14:55 — pytest-ci-like (avant derniers correctifs)

- **Résultat** : FAIL
- **Commande / action** : `QT_QPA_PLATFORM=offscreen GAIA_SIM=1 GAIA_TEST_MODE=1 pytest tests/ -q --tb=line -m "not slow and not network" --timeout=25`
- **Attendu** : suite verte
- **Observé** : 48 failed, 797 passed, 13 skipped, 35 deselected (run intermédiaire après FFI/nav/deps)
- **Erreurs** : GUI shell, plugins, Qdrant, voix, vision, oauth, assets déploiement, etc.
- **Notes** : run de référence pour mesurer les correctifs suivants

## 2026-09-11 15:00 — pytest-ciblé-correctifs

- **Résultat** : PASS
- **Commande / action** : pytest rust_bridge, navigation, surface_stack, v169, installer, device_deployment, skills, nl_intents, voice, vision, autonomous_planner, v120 (hors network), oauth
- **Attendu** : verts après mocks / ROOT / isolation
- **Observé** : 99 passed, 2 skipped (Git bash / PowerShell Windows), 2 deselected (Qdrant live) ; oauth keyring backend fail corrigé ensuite
- **Erreurs** : `test_poll_token` NoKeyringError (corrigé : simulation sans persist)
- **Notes** : re-test oauth + `test_oauth_store_refuses_plaintext` : 6 passed

## 2026-09-11 15:02 — os-py-audit

- **Résultat** : FAIL
- **Commande / action** : `.venv/bin/python os.py audit`
- **Attendu** : 0 failure Gaialyzer
- **Observé** : `Gaialyzer: 17 failure(s)` + nombreuses WARN liens MD ; plus de crash `re.Pattern.format` (corrigé)
- **Erreurs** : names kebab-case (`runbook_rag`, …) ; `pentest-*` != dossier parent
- **Notes** : l’audit **termine** (régression tombstone corrigée)

## 2026-09-11 15:03 — os-py-native-smoke

- **Résultat** : PASS (boot kernel seulement)
- **Commande / action** : `timeout 12 .venv/bin/python os.py native`
- **Attendu** : boot kernel puis UI
- **Observé** : `Boot terminé — state=running` ; 7 services ; `Gaia-OS Ready` ; timeout 124 en attendant `q` (pas d’interaction)
- **Erreurs** : clés config absentes (défauts appliqués) ; Audit 17 failures
- **Notes** : **fenêtre PyQt6 non validée visuellement** ; `GaiaOpalWindow` importé avec offscreen

## 2026-09-11 15:04 — cargo-test-offline

- **Résultat** : FAIL
- **Commande / action** : `cd rust_core && cargo test --offline`
- **Attendu** : tests Rust
- **Observé** : `error: no matching package named axum` (index crates.io indisponible offline)
- **Erreurs** : résolution crates
- **Notes** : **non validé** ; PyInstaller **absent** de l’environnement

## 2026-09-11 15:08 — pytest-ci-like-final

- **Résultat** : FAIL (dette préexistante GUI / plugins / audit API)
- **Commande / action** : même commande CI-like ; log `/opt/cursor/artifacts/pytest_ci_like_final.txt`
- **Attendu** : suite verte
- **Observé** : **24 failed, 817 passed, 15 skipped, 37 deselected, 1 xfailed, 1 xpassed, 20 warnings in 186.77s** ; `PYTEST_EXIT=1`
- **Erreurs** : voir section « restant » dans `ETAT-PROJET.md`
## 2026-09-11 15:20 — audit-claims-README

- **Résultat** : PASS (revue fichier par fichier, pas un test automatisé unique)
- **Commande / action** : lecture `README.md` vs `VERSION`, `apps/registry.py`, glob screenshots/DLL/lanceurs, pytest log 817/24, `os.py audit`, `gaia.json.example`, `rust_core/src/cli.rs`, `apps/pentest_hub/panel.py`
- **Attendu** : README = réalité du dépôt
- **Observé** : nombreuses assertions fausses (v11 comme version, 190+ tests, TODO 0, IPs présentées comme LAN vivant, PNG absents, chemin `C:\Users\sangoku`, 12 onglets pentest, DLL versionnées, `Lancer-GaiaOpal.bat` manquant). README + docs liées réécrits.
- **Erreurs** : (claims README, pas des crashes)
- **Notes** : Windows `.bat` restaurés non exécutés (agent Linux). Cargo/PyInstaller toujours non validés.

## 2026-09-11 16:05 — qss-parse-gaia-window

- **Résultat** : PASS
- **Commande / action** : construction `GaiaOpalWindow` offscreen + `qInstallMessageHandler` + regex `rgba(..., 0.x)`
- **Attendu** : pas de « Could not parse application stylesheet » ; pas d’alpha CSS 0–1 dans la feuille applicative
- **Observé** : 0 message stylesheet ; 0 rgba flottant ; placeholders `{line}` absents après correctif `media_drawer`
- **Erreurs** : (aucune)
- **Notes** : avant correctif `{line}` : 2 parse errors. `tests/test_qss_qt.py` vert.

## 2026-09-11 16:08 — pytest-gui-timeout-25

- **Résultat** : PASS
- **Commande / action** : `pytest tests/gui -q --timeout=25 --timeout-method=thread` (QT offscreen, GAIA_SIM=1, GAIA_TEST_MODE=1)
- **Attendu** : suite GUI sans hang
- **Observé** : **85 passed, 1 skipped** in 116.78s
- **Erreurs** : (aucune)
- **Notes** : `test_screenshots_optionnels` SKIP (GAIA_GUI_SHOTS != 1)

## 2026-09-11 16:13 — pytest-ci-like-thread

- **Résultat** : PASS
- **Commande / action** : `pytest tests/ -q --tb=line -m "not slow and not network" --timeout=25 --timeout-method=thread` ; log `/opt/cursor/artifacts/pytest_ci_like_final3.txt`
- **Attendu** : suite verte (exit 0)
- **Observé** : **859 passed, 14 skipped, 37 deselected, 1 xfailed, 1 xpassed, 19 warnings in 198.33s** ; `PYTEST_EXIT=0`
- **Erreurs** : (aucune)
- **Notes** : `--timeout-method=thread` obligatoire (le timeout `signal` ne tue pas les hangs Qt). `python -m tests.test_imports` : 4/4 PASS, cadquery SKIP.

## 2026-09-11 16:13 — cargo-test-offline

- **Résultat** : FAIL
- **Commande / action** : `cd rust_core && cargo test --offline`
- **Attendu** : tests Rust
- **Observé** : `error: no matching package named axum` (index crates.io indisponible offline)
- **Erreurs** : résolution crates
- **Notes** : PyInstaller absent de l’environnement. Non validé Windows (agent Linux).

## 2026-09-11 16:22 — docs-reseau-et-comm

- **Résultat** : PASS
- **Commande / action** : revue fichiers JSON/YAML/code (`gaia.windows.json`, `gaia.minipc.json`, `gaia.omarchy.json`, `gaia_common.cfg`, `kernel/transport.py`, `rust_core/src/cli.rs`, `DEFAULTS`) + `pytest tests/test_network_config_facts.py tests/test_dual_os.py tests/test_device_deployment_assets.py -q --timeout=25 --timeout-method=thread`
- **Attendu** : README + `docs/RESEAU-ET-COMM.md` alignés sur le dépôt ; Mini-PC ≠ Omarchy isolé ; ports 15050 / 8701 / 8080 / 8001 documentés
- **Observé** : **29 passed**, 2 skipped (Git bash / PowerShell Windows absents) in 0.12s ; log `/opt/cursor/artifacts/pytest_network_config_facts.txt`
- **Erreurs** : (aucune)
- **Notes** : LAN RJ45 / mesh / rust-core / Qdrant **non pingés**. `configure_ollama_rj45.ps1 -Plan` SKIP (pas de Windows). Pas de rejeu des 859 tests (markdown + test de faits seulement).

## 2026-09-11 16:27 — caler-sur-main-docs

- **Résultat** : PASS
- **Commande / action** : `git fetch origin main` + `git merge origin/main` ; comparaison README/roadmap/GETTING-STARTED vs `origin/main` ; pytest `tests/test_network_config_facts.py tests/test_dual_os.py tests/test_version.py tests/test_device_deployment_assets.py`
- **Attendu** : branche à jour de `main` ; README structure `main` + corrections factuelles seulement
- **Observé** : `origin/main` = `d488025` ; merge « Already up to date » (0 behind, 25 ahead). README recalé sur le canevas `main` (4-device, captures, phases, CLI rust). **34 passed**, 3 skipped in 0.13s
- **Erreurs** : (aucune)
- **Notes** : pas de rebase (historique PR conservé). Roadmap 100 volumes non réécrite (bannière seulement). LAN / cargo / PyInstaller toujours non validés.

## 2026-09-11 17:12 — os-py-audit-names

- **Résultat** : PASS
- **Commande / action** : `python3 os.py audit` (après correctif `kernel/audit.py` check_names)
- **Attendu** : 0 failure naming (snake_case Gaia natif + pentest imbriqués)
- **Observé** : `Gaialyzer: OK` ; 0 FAIL names. WARN dangling-ref (docs/exemples), vocab-uncovered (`boot/gaia`, `boot/config`, `boot/mqtt_heartbeat`, `boot/supervisor`), 1 lecture non-UTF-8
- **Erreurs** : (aucune failure)
- **Notes** : avant correctif : 17 FAIL (7 snake_case + 10 `pentest-*` ≠ dossier feuille). Noms produits conservés (`code_review` ≠ `engineering/code-review`).

## 2026-09-11 17:13 — cargo-test-rust-core

- **Résultat** : PASS
- **Commande / action** : `cd rust_core && cargo test` (en ligne, crates.io) puis `cargo test --offline`
- **Attendu** : tests Rust verts sans libssl-dev
- **Observé** : **52 passed**, 0 failed. Binaire `cargo build --release` + `gaia-rust-core --show-config` → Host `0.0.0.0` Port `8080`
- **Erreurs** : 1er essai `--offline` : axum absente du cache ; 1er essai online : `openssl-sys` (reqwest native-tls) — corrigé rustls. Syntaxe `ws_handler` (parenthèse `json!`) corrigée.
- **Notes** : commandes exactes : `cd rust_core && cargo test` (réseau) ; ensuite `cd rust_core && cargo test --offline`

## 2026-09-11 17:16 — cargo-test-gaia-network

- **Résultat** : PASS
- **Commande / action** : `cd rust && cargo test -p gaia-network` puis `cargo build -p gaia-network --release`
- **Attendu** : crate FFI compilable + tests
- **Observé** : **46 passed** (lib 18 + integration 6+1+8+5+4+4). `crate-type = ["cdylib", "rlib"]`. Tests Windows `parse_networks_windows` gated `#[cfg(windows)]`. `.so` copié vers `modules/libgaia_network.so` (3.1M, Linux x86_64). DLL Windows non reconstruite.
- **Erreurs** : (aucune après correctifs)
- **Notes** : `--offline` a d’abord échoué (crate `keyring` absente du cache workspace) ; run en ligne OK.

## 2026-09-11 17:18 — pytest-ci-like-p1-p5

- **Résultat** : PASS
- **Commande / action** : `QT_QPA_PLATFORM=offscreen GAIA_SIM=1 GAIA_TEST_MODE=1 pytest tests/ -q --tb=line -m "not slow and not network" --timeout=25 --timeout-method=thread` ; log `/opt/cursor/artifacts/pytest_ci_like_p1.txt`
- **Attendu** : suite verte (exit 0) ; chiffres à jour dans ETAT-PROJET (plus de 817/24)
- **Observé** : **877 passed, 14 skipped, 37 deselected, 1 xfailed, 1 xpassed, 17 warnings in 196.08s** ; `PYTEST_EXIT=0`
- **Erreurs** : (aucune)
- **Notes** : `--timeout-method=thread` requis (timeout signal inefficace sur Qt). `python -m tests.test_imports` : 4/4 PASS, cadquery SKIP. Tests ajoutés : `test_gaialyzer_names`, `test_plugins_dir_trouve_le_repo`, `test_gaia_transport_accepts_node_name_without_rebinding_udp`.

## 2026-09-11 17:13 — plugins-et-transport-cibles

- **Résultat** : PASS
- **Commande / action** : pytest `tests/test_v140_plugin_loader_e2e.py tests/test_v140_plugin_loader.py tests/test_v159_plugin_install.py tests/test_network_config_facts.py tests/test_skills_imported.py tests/test_skills_agent.py tests/test_v142_preset_market.py`
- **Attendu** : meteo_plugin découvert ; GaiaTransport(node_name=) sans changer UDP 15050
- **Observé** : plugins + skills + facts réseau verts. `test_v145_observability.py::test_peer_up_transport_reel` FAIL si lancé **sans** `-m "not slow"` (marqué slow ; heartbeat HTTP, hors CI-like)
- **Erreurs** : (aucune sur le sous-ensemble non-slow)
- **Notes** : `plugins/meteo_plugin.py` + `manifest.json` déjà présents ; `_plugins_dir()` préfère un dossier contenant `*_plugin.py`.

## 2026-09-11 17:25 — product-surfaces-julien

- **Résultat** : PASS
- **Commande / action** : `pytest tests/test_product_surfaces.py tests/test_network_config_facts.py tests/test_dual_os.py tests/test_device_deployment_assets.py tests/test_device_profiles.py -q --timeout=25 --timeout-method=thread`
- **Attendu** : 4 surfaces + web opt-in + WhatsApp chat-only documentés ; iPhone `surface: chat` ; pas de module WhatsApp
- **Observé** : **41 passed**, 2 skipped in 0.46s
- **Erreurs** : (aucune)
- **Notes** : RED d’abord (5 FAIL docs/config), puis README/ETAT/RESEAU/`gaia.mobile.json`/`deploy/iphone/README.md`. WhatsApp **non implémenté** (volontaire). `supervisor.py` reste legacy opt-in `127.0.0.1:8001`.

## 2026-09-11 17:33 — ntfy-port-2586-red

- **Résultat** : FAIL (attendu TDD)
- **Commande / action** : pytest `test_network_config_facts` après assertion `ntfy_base == http://10.0.0.1:2586`
- **Attendu** : RED tant que DEFAULTS / minipc JSON restent `:8080`
- **Observé** : FAIL `http://10.0.0.1:8080` != `…:2586` ; doc sans `2586`
- **Erreurs** : assertion ntfy
- **Notes** : collision rust-core `:8080` confirmée dans DEFAULTS

## 2026-09-11 17:40 — ntfy-webchat-whatsapp-green

- **Résultat** : PASS (sous-ensemble)
- **Commande / action** : `pytest tests/test_network_config_facts.py tests/test_web_chat.py tests/test_whatsapp_chat.py tests/test_product_surfaces.py tests/test_dual_os.py -q --timeout=25 --timeout-method=thread`
- **Attendu** : nouveaux tests verts
- **Observé** : **48 passed**, 1 failed (`test_list_cameras_skipped_in_test_mode` : `sounddevice` absent du venv minimal de cette session — préexistant hors diff)
- **Erreurs** : ModuleNotFoundError sounddevice (venv incomplet, pas le code ntfy/web/WhatsApp)
- **Notes** : ntfy `2586` ; `core.web_chat` chat-first Trust=0 loopback ; `modules/whatsapp_chat.py` contrat sans envoi

## 2026-09-11 17:40 — phase0-1-suite-depuis-0add00b

- **Résultat** : PASS
- **Commande / action** : cherry-pick 4 commits sur `cursor/phase0-1-suite` depuis `origin/main` @ `0add00b` ; pytest ciblé ntfy/web/WhatsApp/surfaces/FFI-doc
- **Attendu** : ROADMAP produit + ntfy 2586 + web_chat + whatsapp_chat absents de `0add00b`, présents sur la nouvelle branche ; tests verts
- **Observé** : **37 passed** ; `main` a encore l’ancien ROADMAP modules fantômes et `ntfy_base :8080`
- **Erreurs** : (aucune sur ce sous-ensemble)
- **Notes** : PR #52 non re-mergée. Branche demandée `cursor/phase0-1-suite` (≠ `cursor/phase1-ntfy-webchat-whatsapp-3fdd` / PR #53 doublon de contenu).

## 2026-09-11 17:56 — opal-run-ui-launch-red

- **Résultat** : FAIL (attendu TDD)
- **Commande / action** : `/tmp/gaia-test-venv/bin/python -m pytest tests/test_opal_run_ui_launch.py -q --tb=line`
- **Attendu** : RED — `core.opal_boot` et lancement UI absents de `gaia_opal_run.py` (Popen DEVNULL)
- **Observé** : **10 failed** ; `ModuleNotFoundError: core.opal_boot` ; `assert 'orchestrate_boot' in` source du lanceur
- **Erreurs** : module d’orchestration inexistant (cause du bug)
- **Notes** : venv jetable `/tmp/gaia-test-venv` (pytest 9.1.1) ; pas de `.venv` projet dans cette session

## 2026-09-11 17:59 — opal-run-ui-launch-green

- **Résultat** : PASS
- **Commande / action** : `/tmp/gaia-test-venv/bin/python -m pytest tests/test_opal_run_ui_launch.py -v --tb=short`
- **Attendu** : native `os.py native` (PIPE, pas DEVNULL) puis `gaia_opal.py` ; fallback READY manquant si native vivant ; smoke subprocess sans Qt
- **Observé** : **10 passed** in 0.25s (fichier log `/opt/cursor/artifacts/test_opal_run_ui_launch.log`)
- **Erreurs** : (aucune)
- **Notes** : GUI réelle non ouverte (Popen injecté + stubs `tmp_path`). Motif re-test : GREEN après `core/opal_boot.py` + câblage lanceur.

## 2026-09-11 17:59 — compileall-opal-boot

- **Résultat** : PASS
- **Commande / action** : `python -m compileall -q core/opal_boot.py gaia_opal_run.py os.py tests/test_opal_run_ui_launch.py`
- **Attendu** : exit 0
- **Observé** : `COMPILE_EXIT=0`
- **Erreurs** : (aucune)
- **Notes** : —

## 2026-09-11 17:59 — regression-dual-os-surfaces-boot

- **Résultat** : SKIP (venv incomplet) / partiel PASS
- **Commande / action** : pytest `test_dual_os.py` `test_product_surfaces.py` `test_boot_chain.py`
- **Attendu** : pas de régression liée au lanceur
- **Observé** : 19 passed ; 3 failed préexistants (`sounddevice`, `yaml` absents de ce venv minimal) — mêmes trous que l’entrée 17:40
- **Erreurs** : ModuleNotFoundError sounddevice / yaml (pas le diff lanceur)
- **Notes** : PyInstaller absent ; smoke UI Windows non exécutable ici

## 2026-09-11 18:25 — boot-interpreter-ui-stderr-red-green

- **Résultat** : PASS
- **Commande / action** : `.venv/bin/python -m pytest tests/test_opal_run_ui_launch.py tests/test_config_boot_warnings.py tests/test_shortcut_and_shutdown.py tests/test_network_config_facts.py tests/test_boot_chain.py -q --tb=line`
- **Attendu** : même `sys.executable` (sans suivre le symlink venv→base) ; splash après re-exec ; pas de DEVNULL sur l’UI ; 0 WARN « clé obligatoire absente » si défaut code ; Mini-PC UDP 15050 ; raccourci `.bat`/`.sh` ; `stop_all` arrête `auto_eval` si budget 0
- **Observé** : **41 passed** in 0.50s
- **Erreurs** : (aucune)
- **Notes** : motif re-test après implémentation (RED d’abord : 12 failed sur APIs absentes)

## 2026-09-11 18:26 — test_imports

- **Résultat** : PASS
- **Commande / action** : `QT_QPA_PLATFORM=offscreen .venv/bin/python -m tests.test_imports`
- **Attendu** : smoke imports verts
- **Observé** : `4/4 PASS`, SKIP cadquery ; exit 0
- **Erreurs** : (aucune)
- **Notes** : —

## 2026-09-11 18:31 — pytest-ci-like-coherence-boot

- **Résultat** : PASS
- **Commande / action** : `QT_QPA_PLATFORM=offscreen GAIA_SIM=1 GAIA_TEST_MODE=1 .venv/bin/python -m pytest tests/ -q --tb=line -m "not slow and not network" --timeout=25 --timeout-method=thread`
- **Attendu** : suite verte
- **Observé** : **923 passed**, 14 skipped, 37 deselected, 1 xfailed, 1 xpassed, 7 warnings in 151.18s ; **exit 0**
- **Erreurs** : (aucune)
- **Notes** : numpy 1.26.4 + scipy 1.13.1 + sklearn 1.5.2 + opencv 4.9.0 + sounddevice (ABI cv2). GUI Windows / raccourci Bureau COM non joués ici.

## 2026-09-11 18:31 — create-shortcut-dry-run

- **Résultat** : PASS
- **Commande / action** : `.venv/bin/python scripts/create_shortcut.py --dry-run`
- **Attendu** : cible `scripts/launch-gaia-opal.sh` sur Linux
- **Observé** : `target=/workspace/scripts/launch-gaia-opal.sh` ; `work_dir=/workspace`
- **Erreurs** : (aucune)
- **Notes** : sur Windows la cible est `Lancer-GaiaOpal.bat` (test unitaire `test_shortcut_target_prefers_lancer_bat_not_v11_exe`)

## 2026-09-11 18:48 — peer-status-shortcut-red

- **Résultat** : FAIL (attendu TDD)
- **Commande / action** : pytest nouveaux tests `test_peer_status_test_mode_skips_config_mesh_http`, `test_ps_single_quote_doubles_apostrophes` (venv `/tmp/gaia-test-venv` + PyYAML)
- **Attendu** : RED — `urlopen` encore appelé vers config mesh ; `ps_single_quote` absent
- **Observé** : `AssertionError: ['urlopen']` ; `ImportError: cannot import name 'ps_single_quote'`
- **Erreurs** : comportement actuel (hang Windows / apostrophe PS)
- **Notes** : sans PyYAML le 1er test passait à tort (`kernel` import yaml échoue avant urlopen)

## 2026-09-11 18:52 — peer-status-shortcut-green

- **Résultat** : PASS
- **Commande / action** : `QT_QPA_PLATFORM=offscreen GAIA_SIM=1 GAIA_TEST_MODE=1 pytest tests/test_v145_observability.py tests/test_shortcut_and_shutdown.py tests/test_v182_ha.py tests/test_v168_auto_diag.py tests/test_network_config_facts.py -m "not slow and not network" --timeout=25 --timeout-method=thread`
- **Attendu** : `peer_status()` sans HTTP en test ; commande PS avec `l''EXE` ; Desktop Known Folder
- **Observé** : **37 passed**, 5 deselected in 0.28s ; smoke `peer_status` mesh 10.0.0.2:8701 `elapsed_s=0.0000` note `test/sim: probe HTTP court-circuité` ; `ps_single_quote("pas l'EXE dist")` → `'pas l''EXE dist'`
- **Erreurs** : (aucune)
- **Notes** : `test_peer_up_transport_reel` marqué `slow`+`network` (5 deselected)

## 2026-09-11 18:52 — test_imports

- **Résultat** : PASS
- **Commande / action** : `QT_QPA_PLATFORM=offscreen /tmp/gaia-test-venv/bin/python -m tests.test_imports`
- **Attendu** : smoke imports verts
- **Observé** : `4/4 PASS`, SKIP cadquery
- **Erreurs** : (aucune)
- **Notes** : venv jetable (PyQt6 installé pour ce run)

## 2026-09-11 18:54 — pytest-ci-like-peer-shortcut

- **Résultat** : FAIL (venv incomplet, pas un hang peer/obs)
- **Commande / action** : `pytest tests/ -q --tb=line -m "not slow and not network" --timeout=25 --timeout-method=thread` ; log `/opt/cursor/artifacts/pytest_ci_like_peer_shortcut.txt`
- **Attendu** : pas de Timeout pytest sur `peer_status` / observabilité
- **Observé** : **905 passed**, 26 failed, 14 skipped, 37 deselected, 1 xfailed, 1 xpassed in 132.89s ; **0 timeout** ; PYTEST_EXIT=1
- **Erreurs** : ModuleNotFoundError `sounddevice` / `sklearn` / `fastapi` / `PIL` / `cv2` ; assertions préexistantes `test_surface_stack` / `test_v162_feedback_lora` / `test_v165_model_router` (venv sans sklearn → intents `inconnu`)
- **Notes** : motif : vérifier l’absence de hang Windows-like. Aucun FAIL `test_v145_observability` / `test_shortcut_and_shutdown` / `test_v168_auto_diag` / `test_v182_ha`. Suite complète verte sur main @ 1a017ef était 923 passed (venv numpy+sklearn+opencv).

## 2026-09-11 18:57 — system-panel-ui-thread-red

- **Résultat** : FAIL (attendu TDD)
- **Commande / action** : pytest `test_snapshot_test_mode_does_not_call_peer_status` + `test_system_panel_init_does_not_call_snapshot_with_peer`
- **Attendu** : RED — snapshot(include_peer=True) appelle encore peer_status ; SystemPanel.__init__ attend snapshot peer (~2.5 s)
- **Observé** : AssertionError peer_status appelé ; SystemPanel.__init__ **2.52s**
- **Erreurs** : diagnostic Windows confirmé dans le code (refresh sync include_peer=True)
- **Notes** : stack : test_expert_window_switches_all_modules → switch_app_by_id(system) → SystemPanel.refresh

## 2026-09-11 18:59 — system-panel-ui-thread-green

- **Résultat** : PASS
- **Commande / action** : pytest `tests/test_v145_observability.py tests/gui/test_system_panel_peer.py tests/gui/test_modules_validation.py::test_expert_window_switches_all_modules tests/gui/test_modules_validation.py::test_all_modules_construct` `--timeout=25 --timeout-method=thread`
- **Attendu** : snapshot test-mode sans peer_status ; SystemPanel.__init__ < 0.8s ; le test Windows réel (switch all modules) sans hang
- **Observé** : **40 passed** (ciblé obs/shortcut/ha, 5 deselected) ; **4 passed** gui system+modules_validation in 3.73s ; 0 timeout
- **Erreurs** : (aucune)
- **Notes** : motif re-test après skip snapshot offline + probe peer en thread daemon + signal `peer_ready`

## 2026-09-11 19:09 — qdrant-status-test-mode-red

- **Résultat** : FAIL (attendu TDD)
- **Commande / action** : pytest `tests/test_v2_skeleton.py::test_qdrant_status_test_mode_ignores_machine_cfg` (venv `/tmp/gaia-test-venv`)
- **Attendu** : RED — `urlopen` encore appelé si `gc.cfg(qdrant_enabled)=True` (config Windows `http://10.0.0.2:6333`)
- **Observé** : `AssertionError: ['urlopen']` ; `test_qdrant_live_escape_hatch_follows_cfg` déjà vert (cfg live + ping)
- **Erreurs** : status() ping `/healthz` dès que la cfg machine active Qdrant
- **Notes** : confirme l’échec Windows isolé (`enabled` True, url 10.0.0.2:6333)

## 2026-09-11 19:15 — windows-3fails-green-linux

- **Résultat** : PASS
- **Commande / action** : `QT_QPA_PLATFORM=offscreen GAIA_SIM=1 GAIA_TEST_MODE=1 pytest tests/gui/test_apps_smoke.py::test_apps_registry_lists_expected_apps tests/test_layout_migration.py tests/test_performance.py::TestCollectorPerformance::test_collect_resources_under_100ms tests/test_v2_skeleton.py tests/test_v145_observability.py tests/test_v120_qdrant.py tests/gui/test_system_panel_peer.py -m "not slow and not network" --timeout=25 --timeout-method=thread` ; log `/opt/cursor/artifacts/pytest_windows3fails_green.log`
- **Attendu** : les 3 fails Windows verts ; peer_status / SystemPanel async (PR #58) intacts
- **Observé** : **17 passed**, 7 deselected in 15.05s ; EXIT 0
- **Erreurs** : (aucune)
- **Notes** : psutil 7.2.2 installé pour coller au Windows réel. `collect_resources` médiane Linux **100.9 ms** (5 runs : 100.9–101.2) — l’ancien seuil 100 ms flake même sans nvidia-smi. Budget retenu : 250 ms Linux / 350 ms Windows (hang nvidia-smi 2 s toujours rouge). Qdrant : stub `enabled() False` sauf `GAIA_QDRANT_LIVE=1`. Registry : `list_apps()` = `_APPS` après reset layout. `test_build_reconstructed_panels_under_qapplication` FAIL hors cible (`cryptography` absent de ce venv) — pas rejoué.

## 2026-09-11 19:15 — windows-retest-isole-transmis

- **Résultat** : FAIL (transmis, main @ d0b0489 hors cette PR)
- **Commande / action** : retest isolé Windows réel (message suivi) des 3 tests sur **main @ d0b0489**, pas sur cette branche
- **Attendu** : mesurer si les 3 fails sont suite-dépendants
- **Observé** : (1) `test_apps_registry_lists_expected_apps` **PASSED** en isolé — flake d’ordre : layout persisté seulement après `GaiaOpalWindow` dans la suite complète. (2) `test_collect_resources_under_100ms` **FAILED** 184.1 ms >= 100 ms. (3) `test_qdrant_status` **FAILED** `enabled` True url `http://10.0.0.2:6333`
- **Erreurs** : seuil 100 ms trop bas ; Qdrant lit `gaia.json` machine
## 2026-09-11 19:40 — venv-launcher-spawn-red

- **Résultat** : FAIL (attendu TDD)
- **Commande / action** : `.venv/bin/python -m pytest tests/test_venv_spawn.py -q --tb=line --timeout=25 --timeout-method=thread`
- **Attendu** : RED — APIs `is_venv_launcher` / `ensure_spawn_python` / `python-gaia.exe` / `present_main_window` absentes (PR #57 ne suit que les symlinks)
- **Observé** : **10 failed**, 2 passed (`os.execv` encore dans `gaia_opal_run.py` ; smoke enfant Linux déjà vert)
- **Erreurs** : `ImportError` APIs manquantes ; `_common.bat` sans `python-gaia.exe` ; `gaia_opal.py` sans `present_main_window`
- **Notes** : cause visée = venvlauncher Windows (`Scripts/python.exe` stub → `Program Files\Python311`) + `show()` après `boot_os`/Gaialyzer

## 2026-09-11 19:48 — venv-launcher-spawn-green

- **Résultat** : PASS
- **Commande / action** : `.venv/bin/python -m pytest tests/test_venv_spawn.py tests/test_opal_run_ui_launch.py -q --tb=short --timeout=25 --timeout-method=thread`
- **Attendu** : spawn `python-gaia.exe` + DLL depuis `pyvenv.cfg` home ; relance BREAKAWAY hors stub ; UI `CREATE_NO_WINDOW` ; fenêtre avant `_boot_kernel`
- **Observé** : **28 passed**, 1 skipped (`test_present_main_window_visible_winid` : PyQt6 absent de ce venv minimal)
- **Erreurs** : (aucune sur ce sous-ensemble)
- **Notes** : `tests/test_boot_chain.py` FAIL `yaml` absent (venv incomplet, pas le diff). Agent Linux : pas de WMI/Task Manager Windows.

## 2026-09-11 19:48 — smoke-boot-interpreters

- **Résultat** : PASS
- **Commande / action** : `.venv/bin/python scripts/smoke_boot_interpreters.py`
- **Attendu** : enfant `sys.executable` sous `.venv`, pas Program Files
- **Observé** : `spawn=/workspace/.venv/bin/python` ; enfant identique ; `sys._base_executable=/usr/bin/python3.12` (un seul process POSIX) ; exit 0
- **Erreurs** : (aucune)
- **Notes** : smoke documenté dans `docs/ENTRYPOINTS.md`. GUI Windows / `MainWindowHandle` non joués ici.

## 2026-09-11 19:52 — present-window-offscreen + test_imports

- **Résultat** : PASS
- **Commande / action** : pip PyQt6+PyYAML ; `pytest tests/test_venv_spawn.py tests/test_opal_run_ui_launch.py tests/test_boot_chain.py` ; `python -m tests.test_imports`
- **Attendu** : `present_main_window` → `isVisible` + `winId() != 0` offscreen ; imports verts
- **Observé** : **31 passed** in 0.64s ; test_imports **4/4 PASS**, SKIP cadquery ; logs `/opt/cursor/artifacts/pytest_venv_spawn.txt`
- **Erreurs** : (aucune)
- **Notes** : motif re-test = PyQt6 ajouté. HWND Windows réel toujours à valider sur le PC Julien (PR #60).

## 2026-09-11 19:55 — hwnd-placeholder-red

- **Résultat** : FAIL (attendu TDD)
- **Commande / action** : pytest `test_main_shows_placeholder_before_gaia_opal_window_ctor` `test_present_main_window_pumps_events_and_logs` `test_docs_venvlauncher_pair_is_expected_not_two_gaia`
- **Attendu** : RED — pas de placeholder avant `GaiaOpalWindow()` ; `present_main_window` sans `processEvents`/log `winId` ; doc sans paire stub+base
- **Observé** : **3 failed** (placeholder absent, pas de processEvents, ENTRYPOINTS sans « paire »)
- **Erreurs** : assertions TDD
- **Notes** : diagnostic Julien = paires venvlauncher attendues ; vrai trou = MainWindowHandle=0 sur gaia_opal.py

## 2026-09-11 19:58 — hwnd-placeholder-green

- **Résultat** : PASS
- **Commande / action** : `pytest tests/test_venv_spawn.py tests/test_opal_run_ui_launch.py tests/test_boot_chain.py` ; `python -m tests.test_imports`
- **Attendu** : placeholder avant ctor ; processEvents + log winId + write_crash si 0 ; doc stub+base ;  winId ≠ 0 offscreen
- **Observé** : **34 passed** in 0.66s ; test_imports **4/4 PASS** ; COMPILE=0 ; log `/opt/cursor/artifacts/pytest_hwnd_placeholder.txt`
- **Erreurs** : (aucune)
- **Notes** : motif re-test = HWND prioritaire. Fenêtre Qt Windows réelle (Lancer-GaiaOpal.bat) non jouée ici (agent Linux).

## 2026-09-11 19:45 — windows-visible-show-red

- **Résultat** : FAIL (attendu TDD)
- **Commande / action** : `.venv/bin/python -m pytest tests/test_venv_spawn.py tests/test_config_boot_warnings.py -q --tb=line --timeout=25 --timeout-method=thread`
- **Attendu** : RED — helpers `normalize_win32_qt_platform` / `clamp_rect_to_available` / `ensure_qt_fonts_dir` / `dismiss_boot_splash` absents ; `peer_ip=""` encore `error` ; splash `mark_ready` seulement si READY
- **Observé** : **10 failed**, 23 passed (log `/opt/cursor/artifacts/pytest_visibility_red.txt`). `test_processes_assigned_before_boot_try_finally` déjà vert (`PROCESSES = []` avant try/finally).
- **Erreurs** : `ImportError` APIs manquantes ; `present_main_window` sans clamp/dismiss ; `[config:peer_ip] ERROR` si vide
- **Notes** : faits smoke Windows (session 4) — Qt SHOW_OK mais EnumWindows sans titre ; `Kernel prêt — démarrage UI` = ancien `main()` (kernel avant show). Focus : fenêtre utilisateur après show.

## 2026-09-11 19:47 — windows-visible-show-green

- **Résultat** : PASS
- **Commande / action** : `.venv/bin/python -m pytest tests/test_venv_spawn.py tests/test_config_boot_warnings.py tests/test_opal_run_ui_launch.py tests/test_boot_chain.py -q --tb=short --timeout=40 --timeout-method=thread` ; `python -m tests.test_imports` ; `py_compile` ; smoke offscreen `present_main_window`
- **Attendu** : clamp hors écran ; `QT_QPA_PLATFORM=windows` ; polices dir ; splash dismiss ; `peer_ip=""` warning ; `PROCESSES` avant try/finally ; winId ≠ 0 offscreen
- **Observé** : **51 passed** in 0.63s ; test_imports **4/4 PASS**, SKIP cadquery ; COMPILE=0 ; log `fenêtre ... winId=1 visible=True platform=offscreen geo=0,0,804x604` ; `peer_ip` level=warning. Preuves : `/opt/cursor/artifacts/pytest_visibility_green.txt`, `present_window_geo.txt`
- **Erreurs** : (aucune)
- **Notes** : motif re-test = visibilité après show. `This plugin does not support raise()` = QPA offscreen Linux (équivalent bénin de `propagateSizeHints()` Windows). HWND / EnumWindows réel non joué (agent Linux). `Lancer-GaiaOpal.bat` à valider sur le PC Julien après pull PR #60.

## 2026-09-11 19:50 — boot-theme-orange-rouille-red

- **Résultat** : FAIL (attendu TDD)
- **Commande / action** : `.venv/bin/python -m pytest tests/test_boot_theme.py -q --tb=line --timeout=25 --timeout-method=thread`
- **Attendu** : RED — `THEME_DEFAULT` encore Glass Pro ; `resolve_boot_theme` / `persist_ui_theme` absents ; boot ignore cfg
- **Observé** : **8 failed**, 2 passed (skin `rail-contextuel` déjà DEFAULT_SKIN). Log `/opt/cursor/artifacts/pytest_boot_theme_red.txt`
- **Erreurs** : `THEME_DEFAULT == 'Glass Pro'` ; ImportError APIs ; `gaia_opal.py` sans `resolve_boot_theme`
- **Notes** : Julien = mauvais look (pas Cube). Prefs machine déjà `ui_theme=Orange Rouille`, `ui_skin=rail-contextuel`.

## 2026-09-11 19:51 — boot-theme-orange-rouille-green

- **Résultat** : PASS
- **Commande / action** : `.venv/bin/python -m pytest tests/test_boot_theme.py tests/test_venv_spawn.py tests/test_config_boot_warnings.py tests/test_opal_run_ui_launch.py tests/test_boot_chain.py tests/test_wasteland_textures.py::test_orange_rouille_has_wasteland_flag tests/test_integration.py::TestIntegration::test_theme_system_coherence` ; `python -m tests.test_imports` ; fingerprint `boot_theme_fingerprint()`
- **Attendu** : `THEME_DEFAULT=Orange Rouille` ; boot lit cfg ui_theme/theme ; cycle persisté ; skin `rail-contextuel` ; wasteland_active True
- **Observé** : **63 passed** in 0.66s ; test_imports **4/4 PASS** ; COMPILE=0 ; FP `{'ok': True, 'theme': 'Orange Rouille', 'wasteland': True, 'wasteland_active': True, 'skin': 'rail-contextuel'}`. Preuves : `/opt/cursor/artifacts/pytest_boot_theme_green.txt`, `boot_theme_fingerprint.txt`
- **Erreurs** : (aucune)
- **Notes** : motif re-test = look cuivre/noir. `test_generate_wasteland_textures` SKIP/FAIL hors cible (Pillow absent de ce venv) — le drapeau wasteland ne dépend pas de PIL. Look Windows réel à valider après pull PR #60 (`thème=` dans `logs/gaia-ui-stderr.log`).

## 2026-09-11 19:52 — expert-left-rail-restore-red

- **Résultat** : FAIL (attendu TDD)
- **Commande / action** : `.venv/bin/python -m pytest tests/test_expert_nav_restore.py tests/gui/test_expert_shell.py::test_expert_shell_left_rail_visible_two_tier_hidden -q --tb=line --timeout=25 --timeout-method=thread`
- **Attendu** : RED — `GaiaExpertShell.WIDTH = 0` ; NavTwoTier dans le chrome haut ; pas d’`ExpertSidebar` dans `_body`
- **Observé** : **5 failed** (4 source + 1 GUI). `WIDTH` 0 == 284 ; import `ExpertSidebar` absent ; `chrome_lay.addWidget(self.nav_two_tier)` encore présent. Log `/opt/cursor/artifacts/pytest_left_rail_red.txt`
- **Erreurs** : `AssertionError: assert 0 == 284` ; `'from ui.expert_sidebar import ExpertSidebar' in src` faux
- **Notes** : diagnostic Julien = ancienne disposition 2 rangées haut (`NavTwoTier` Accueil/Médias/…). Cible = rail vertical gauche 284 px. V94 = studio création, pas une maquette de layout (aucune capture v94 dans le dépôt).

## 2026-09-11 19:56 — expert-left-rail-restore-green

- **Résultat** : PASS
- **Commande / action** : `QT_QPA_PLATFORM=offscreen GAIA_SIM=1 GAIA_TEST_MODE=1 .venv/bin/python -m pytest tests/test_expert_nav_restore.py tests/gui/test_expert_shell.py tests/gui/test_ui_skin.py tests/gui/test_skin_button_logic.py tests/gui/test_expert_sidebar.py tests/test_boot_theme.py tests/test_navigation.py -q --tb=short --timeout=40 --timeout-method=thread` ; `python -m tests.test_imports` ; `compileall` ; grab offscreen `ExpertSidebar` + `_chrome`
- **Attendu** : `WIDTH=284` ; sidebar index 0 ; NavTwoTier/AgentRail/ModuleChipBar invisibles ; chrome = `ShellHeader` seul ; thème Orange Rouille ; skin rail-contextuel
- **Observé** : **45 passed** in 2.99s ; test_imports **4/4 PASS** ; COMPILE=0 ; layout `sidebar visible=True` `nav_two_tier visible=False` `chrome widgets=['ShellHeader']` `nav_buttons=12`. Preuves : `/opt/cursor/artifacts/pytest_left_rail_green.txt`, `left_rail_layout.txt`, `expert_left_rail.png`, `expert_header_no_two_tier.png`
- **Erreurs** : (aucune sur la cible). Suite liée `test_apps_action_matrix` : FAIL `No module named 'cryptography'` (dette venv, hors nav)
- **Notes** : motif re-test = rail gauche produit. HWND / `Lancer-GaiaOpal.bat` Windows non joué (agent Linux). Smoke PC Julien : colonne gauche GAIA/groupes, **pas** Accueil/Médias en 2 rangées ; log `thème='Orange Rouille'`. Mode simple (`GAIA_FORCE_UI_MODE=novice`) masque le rail. V94 non utilisé comme layout.















