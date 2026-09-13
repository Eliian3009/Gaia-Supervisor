# TEST_LOG — Gaia-Supervisor

Journal unique des vérifications réellement exécutées (agent cloud, 2026-09-11).
Environnement : Linux, Python 3.12.3, venv `/workspace/.venv`, `QT_QPA_PLATFORM=offscreen`.

## 2026-09-11 22:50 — opal-functional-new-tests

- **Résultat** : PASS
- **Commande / action** : `QT_QPA_PLATFORM=offscreen .venv/bin/python -m pytest tests/test_theme_boot.py tests/test_provider_manager.py tests/test_network_control.py tests/test_skills_tools_catalog.py tests/test_rag_opal_wiring.py tests/test_pentest_offensive_refused.py -q`
- **Attendu** : thème Orange Rouille, 19 providers + Ollama live, FFI/fallback réseau FR, catalogue skills lecture seule, RAG registre+smoke, pentest offensif refusé
- **Observé** : **20 passed** in 0.24s
- **Erreurs** : (aucune)
- **Notes** : log `/opt/cursor/artifacts/pytest_opal_functional.log`

## 2026-09-11 22:51 — test_imports-compileall

- **Résultat** : PASS
- **Commande / action** : `.venv/bin/python -m tests.test_imports` ; `python -m compileall` sur les modules touchés
- **Attendu** : imports smoke verts ; bytecode OK
- **Observé** : `4/4 PASS`, SKIP cadquery ; `COMPILE_OK`
- **Erreurs** : (aucune)
- **Notes** : `gaia_opal` importable avec PyQt6

## 2026-09-11 22:52 — related-suite-notes

- **Résultat** : PASS (ciblé rust_bridge / skills / rag v122)
- **Commande / action** : pytest `test_rust_bridge.py` `test_v122_capture_rag.py` `test_skills_imported.py` (+ panels_smoke)
- **Attendu** : pas de régression FFI / RAG / skills
- **Observé** : rust_bridge + v122 + skills verts ; `test_all_panels_importable` FAIL `cryptography` absent (dette venv, hors scope)
- **Erreurs** : `mail: ModuleNotFoundError: cryptography`
- **Notes** : `test_generate_wasteland_textures` FAIL `PIL` absent (préexistant). `test_integration` segfault Qt hors QApplication (préexistant). Non rejoués après correctif typo Qt-safe.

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
- **Notes** : motif re-test = confirmation causes. Alignement registry conservé (suite complète). Budget 350 ms Windows couvre 184.1 ms. Stub Qdrant sous GAIA_TEST_MODE.

## 2026-09-12 00:48 — cargo-workspace-build

- **Résultat** : PASS
- **Commande / action** : `cd rust && cargo build --workspace`
- **Attendu** : workspace (10 crates) compile
- **Observé** : `Finished dev profile` exit 0 ; warnings préexistantes `gaia-network` (unused `iface` / `parse_signal` / `xml_escape`)
- **Erreurs** : (aucune)
- **Notes** : aucun membre exclu. `gaia-desktop` (Tauri) compile toujours.

## 2026-09-12 00:48 — cargo-test-workspace

- **Résultat** : PASS
- **Commande / action** : `cd rust && cargo test --workspace --offline`
- **Attendu** : tests crates verts, y compris ffi_json / search_path
- **Observé** : exit 0 ; nouveaux tests create (3) + system ffi_json (2) + knowledge search_path (2) + comfyui (4) + system_telemetry (5) + workspace_index (7) OK
- **Erreurs** : (aucune)
- **Notes** : motif = validation FFI JSON + API search_path

## 2026-09-12 00:49 — pytest-rust-ffi

- **Résultat** : PASS
- **Commande / action** : `GAIA_TEST_MODE=1 pytest tests/test_rust_bridge.py tests/test_rust_create_system.py tests/test_rust_ffi_live.py tests/test_dual_os.py -k "not list_cameras"`
- **Attendu** : fallback TEST_MODE + live ctypes contre cdylib
- **Observé** : **60 passed**, 1 deselected ; log `/opt/cursor/artifacts/pytest_rust_ffi.log`
- **Erreurs** : (aucune)
- **Notes** : `test_list_cameras_skipped_in_test_mode` SKIP/hors cible (`sounddevice` absent du venv léger). Live FFI : system telemetry, dream_seed, knowledge_search_path.

## 2026-09-12 00:49 — rust-ffi-live-probe

- **Résultat** : PASS
- **Commande / action** : `python` `dll_info` + `system_telemetry` + `create_status` + `dream_seed` + `knowledge_search("Gaia", root="docs")` sans `GAIA_TEST_MODE`
- **Attendu** : 4 libs chargées ; télémétrie réelle ; ComfyUI NON DISPONIBLE véridique ; hits knowledge
- **Observé** : network/create/system/knowledge `available=true` depuis `modules/libgaia_*.so` ; telemetry `source=rust-sysinfo-ffi` `is_simulated=false` ; create `available=false` (8188 absent) ; 50 hits docs ; log `/opt/cursor/artifacts/rust_ffi_live_probe.log`
- **Erreurs** : (aucune)
- **Notes** : `wifi_status` Rust OK (échec scan Linux sans netsh — attendu)

## 2026-09-12 00:50 — test_imports-offscreen

- **Résultat** : PASS
- **Commande / action** : `QT_QPA_PLATFORM=offscreen GAIA_TEST_MODE=1 python -m tests.test_imports`
- **Attendu** : `gaia_opal` importable
- **Observé** : `4/4 PASS`, SKIP cadquery
- **Erreurs** : (aucune)
- **Notes** : PyQt6 installé dans `/tmp/gaia-rust-venv`

## 2026-09-12 00:53 — bench-baseline-schema

- **Résultat** : PASS
- **Commande / action** : `pytest tests/test_bench_baseline.py`
- **Attendu** : schéma cold/steady/throughput + catégories network/create/system
- **Observé** : **3 passed**
- **Erreurs** : (aucune)
- **Notes** : TDD contrat `scripts/bench_baseline.py`

## 2026-09-12 00:54 — cargo-bench-no-run

- **Résultat** : PASS
- **Commande / action** : `cargo bench --no-run -p gaia-network -p gaia-create -p gaia-system -p gaia-knowledge`
- **Attendu** : Criterion compile
- **Observé** : `Finished bench profile` ; `create_hot_path --quick` : dream_seed 254 ns, dream_seed_json 1.13 µs
- **Erreurs** : (aucune)
- **Notes** : gnuplot absent, backend plotters

## 2026-09-12 00:54 — bench-examples-and-baseline

- **Résultat** : PASS
- **Commande / action** : `cargo run --example bench_{network,create,system} --release` ; `python scripts/bench_baseline.py --backend both`
- **Attendu** : chiffres cold/steady/ops ; JSON Python + Rust
- **Observé** : logs `/opt/cursor/artifacts/bench_*.txt` et `/opt/cursor/artifacts/benchmarks/baseline_*.json` ; tableau dans `docs/BENCHMARKS-FFI.md`
- **Erreurs** : (aucune)
- **Notes** : Python `network_scan` = SIM Linux ; Rust = scan local réel. Pas de face_detect.

## 2026-09-12 00:50 — compileall-ffi-surfaces

- **Résultat** : PASS
- **Commande / action** : `python -m compileall` gaia_ffi, rust_bridge, panneaux Opal touchés, knowledge, tests
- **Attendu** : exit 0
- **Observé** : `COMPILE_EXIT=0`
- **Erreurs** : (aucune)
- **Notes** : —

## 2026-09-12 20:30 — opal-layout-etats-incoherences

- **Résultat** : PASS
- **Commande / action** : `QT_QPA_PLATFORM=offscreen GAIA_SIM=1 GAIA_TEST_MODE=1 pytest tests/test_live_status.py tests/test_ui_text.py tests/gui/test_nav_exclusive.py tests/gui/test_opal_layout_consistency.py tests/test_navigation.py tests/gui/test_expert_sidebar.py tests/gui/test_insight_rail.py tests/gui/test_status_column.py tests/test_critical_files.py -q --timeout=40 --timeout-method=thread` ; `python -m tests.test_imports` ; captures offscreen console V0.1 (`gaia_opal_v93.GaiaOpalWindow`)
- **Attendu** : un seul item nav actif ; Ollama même vérité LIVE/Chat ; erreur Chat non collée au compteur ; Santé sans chevauchement VRAM ; smoke `gaia_opal.GaiaOpalWindow`
- **Observé** : **18 passed** (live+ui_text+nav+layout) ; **29 passed** (nav/sidebar/insight/status/critical) ; `test_imports` 4/4 PASS ; nav Accueil→Config : un seul `nav_id` coché ; Chat `Ollama injoignable (127.0.0.1:11434)` + compteur `0 caractères` séparés ; LIVE Ollama `Hors ligne` (aligné Chat)
- **Erreurs** : (aucune sur ce sous-ensemble)
- **Notes** : motif = correctifs layout/états V0.1. `cv2` absent → page Reconnaissance placeholder. `test_loop2_regressions` / `test_surface_stack` FAIL préexistants (ToolRegistry / texture QSS) hors diff. PyInstaller non relancé.

## 2026-09-12 20:26 — terrain-eliian-ollama-refused-vs-en-ligne

- **Résultat** : PASS
- **Commande / action** : `QT_QPA_PLATFORM=offscreen GAIA_SIM=1 GAIA_TEST_MODE=1 pytest tests/test_live_status.py tests/test_ui_text.py tests/gui/test_nav_exclusive.py tests/gui/test_opal_layout_consistency.py -q --timeout=40 --timeout-method=thread` ; même env sur `tests/gui/test_insight_rail.py tests/gui/test_status_column.py tests/test_critical_files.py` ; `python -m tests.test_imports` ; sonde réelle `probe_ollama()` + captures offscreen `gaia_opal_v93.GaiaOpalWindow` (Ollama arrêté sur la VM)
- **Attendu** : refus TCP `127.0.0.1:11434` → jamais « En ligne » ; pas de snap/cache ; Accueil / ÉTAT LIVE / Chat / Config = même vérité ; GET `/api/tags` sur `gc.ollama_host_port()`
- **Observé** : **26 passed** (live+ui_text+nav+layout) ; **17 passed** (insight/status/critical) ; `test_imports` 4/4 PASS. Socket réel : `ConnectionRefusedError` errno 111. Probe : `ok=false`, `label=Hors ligne`, `fresh=true`, `error=Ollama injoignable (127.0.0.1:11434)`. UI : Accueil `○ Ollama — Hors ligne` ; LIVE `Hors ligne` ; Chat combo `Ollama hors ligne` + statut `Ollama injoignable (127.0.0.1:11434)` séparé de `0 caractères` ; Config `○ Ollama — Hors ligne`
- **Erreurs** : (aucune sur ce sous-ensemble)
- **Notes** : motif = re-test terrain Eliian (LIVE stale « En ligne » alors que Ollama arrêté). Pas de calib modèles. `tests/config/gaia.json` muté par un test (`ui_skin`) puis restauré, non commité.

## 2026-09-13 01:34 — rust-gaia-network-ffi-json-red

- **Résultat** : FAIL (attendu, TDD)
- **Commande / action** : `cd rust && cargo test -p gaia-network --test ffi_json --offline`
- **Attendu** : échec car `network_telemetry_json` absent
- **Observé** : `error[E0432]: unresolved imports … network_telemetry_json`
- **Erreurs** : symbole pas encore dans le crate
- **Notes** : motif = RED avant implémentation FFI télémétrie

## 2026-09-13 01:36 — rust-gaia-network-full

- **Résultat** : PASS
- **Commande / action** : `cd rust && cargo test -p gaia-network --offline`
- **Attendu** : suite crate verte après FFI
- **Observé** : 48 passed (lib 18 + authorized_decrypt 6 + connection 1 + ffi_json 2 + discovery 8 + deep_diagnostic 5 + secure_terminal 4 + windows_connection 4)
- **Erreurs** : warnings wifi.rs `parse_signal` / `xml_escape` unused (préexistants)
- **Notes** : `gaia-system` / `gaia-create` / `gaia-knowledge` aussi verts (`cargo test -p … --offline`)

## 2026-09-13 01:36 — pytest-ffi-fallback

- **Résultat** : PASS
- **Commande / action** : `GAIA_TEST_MODE=1 PYTHONPATH=. pytest tests/test_rust_create_system.py tests/test_rust_bridge.py tests/test_bench_baseline.py tests/test_error_handling.py`
- **Attendu** : fallback Python `backend=python`, contrat `{ok, telemetry|diagnostic}`
- **Observé** : 64 passed sur ce sous-ensemble (hors `test_dual_os` sounddevice SKIP/FAIL préexistant)
- **Erreurs** : (aucune sur les fichiers ciblés)
- **Notes** : `network_telemetry` source=`python-fallback` ; `create_poll_job("")` → `job_id vide`

## 2026-09-13 01:37 — live-ffi-stale-modules-so

- **Résultat** : FAIL (copie `modules/libgaia_network.so` périmée)
- **Commande / action** : `pytest tests/test_rust_ffi_live.py` (candidat `modules/` en premier)
- **Attendu** : symbole `network_telemetry_ffi`
- **Observé** : `undefined symbol: network_telemetry_ffi` sur l’ancienne .so 3.1 Mo
- **Erreurs** : AttributeError ctypes
- **Notes** : motif = rebuild release + copie `modules/` + préférence `rust/target` dans le test live

## 2026-09-13 01:38 — live-ffi-network-telemetry

- **Résultat** : PASS
- **Commande / action** : `cargo build --release -p gaia-network` ; copie `modules/libgaia_network.so` ; `pytest tests/test_rust_ffi_live.py` ; appels `gaia_ffi.network_telemetry` / `network_diagnostic` sans `GAIA_TEST_MODE`
- **Attendu** : `backend=rust`, télémétrie réelle, fallback TEST_MODE inchangé
- **Observé** : 4 passed live ; `interfaces_count=3`, `connectivity=online`, `source=rust-sysinfo-ffi`, diagnostic `degraded` (DNS 0) ; TEST_MODE → `python-fallback` ; `nm -D` exporte `network_telemetry_ffi` / `snapshot` / `diagnostic`
- **Erreurs** : (aucune)
- **Notes** : `gaia_network.dll` Windows **non** rebuild sur cette VM Linux — à relancer via `python scripts\build_dll.py` sur PC-Puissance

## 2026-09-13 01:38 — pytest-ffi-suite-rejeu

- **Résultat** : PASS
- **Commande / action** : `python -m compileall` surfaces FFI ; `pytest` create_system + rust_bridge + bench + error_handling + rust_ffi_live
- **Attendu** : verts après copie .so
- **Observé** : `COMPILE_OK` ; **77 passed**
- **Erreurs** : (aucune)
- **Notes** : motif = re-test après rebuild .so

## 2026-09-13 01:39 — network-panel-smoke-offscreen

- **Résultat** : PASS
- **Commande / action** : `QT_QPA_PLATFORM=offscreen GAIA_TEST_MODE=1 pytest tests/gui/test_apps_smoke.py -k network_panel`
- **Attendu** : `NetworkPanel` a `net_health_status` + `_refresh_network_health`
- **Observé** : 1 passed, 2 deselected
- **Erreurs** : (aucune)
- **Notes** : `test_build_reconstructed_panels` FAIL préexistant (`cryptography` absent) — hors diff
## 2026-09-13 01:50 — open-notebook-client-red

- **Résultat** : FAIL (attendu TDD)
- **Commande / action** : `/tmp/gaia-onb-venv/bin/python -m pytest tests/test_open_notebook.py -q --tb=line`
- **Attendu** : RED — client, compose, DEFAULTS, sonde absents
- **Observé** : **14 failed** (`ModuleNotFoundError: modules.open_notebook_client`, `KeyError: open_notebook`, compose/README/.env.example absents, `probe_open_notebook` absent)
- **Erreurs** : feature absente (cause du RED)
- **Notes** : venv jetable `/tmp/gaia-onb-venv` (pytest 9.1.1, PyQt6)

## 2026-09-13 02:05 — open-notebook-green

- **Résultat** : PASS
- **Commande / action** : `QT_QPA_PLATFORM=offscreen GAIA_SIM=1 GAIA_TEST_MODE=1 pytest tests/test_open_notebook.py tests/gui/test_rag_open_notebook.py tests/test_live_status.py tests/test_network_config_facts.py::test_defaults_keep_qdrant_and_mqtt_off_and_local_ollama tests/test_panels_smoke.py::test_no_top_level_cv2_torch_in_panels` ; `python -m tests.test_imports` ; `compileall` client/panel/live_status
- **Attendu** : client HTTP mocké ; compose sans Ollama imbriqué ; onglet Documents si API down ; sondes live intactes
- **Observé** : **30 passed** ; `test_imports` 4/4 PASS, cadquery SKIP ; `COMPILE_EXIT=0`. `test_network_config_facts` yaml / `test_all_panels_importable` cryptography : FAIL préexistants (venv minimal, hors diff)
- **Erreurs** : (aucune sur le sous-ensemble Open Notebook)
- **Notes** : Docker non lancé (volontaire). GUI offscreen uniquement. Motif = GREEN après client + onglet RagPanel + sidecar compose.

## 2026-09-13 02:20 — open-notebook-tab-compact

- **Résultat** : PASS
- **Commande / action** : rejeu `pytest tests/test_open_notebook.py tests/gui/test_rag_open_notebook.py tests/test_live_status.py` ; captures offscreen RagPanel (API simulée up/down)
- **Attendu** : 28 verts ; onglet compact avec ask visible ; fallback hors ligne
- **Observé** : **28 passed** ; captures `/opt/cursor/artifacts/rag_open_notebook_online.png` et `rag_open_notebook_offline.png` ; ask « Qu'est-ce que Gaia ? » + réponse mockée ; message Docker arrêté
- **Erreurs** : (aucune)
- **Notes** : motif = QScrollArea + hauteurs réduites (ask était hors viewport). Thème Orange Rouille non appliqué (panneau isolé hors GaiaOpalWindow). `test_primary_actions_callable` FAIL préexistant (`cryptography` absent du venv).












