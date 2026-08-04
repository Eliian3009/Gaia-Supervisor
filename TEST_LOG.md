# TEST_LOG — Gaia-OS / Gaia-Opal

Journal de vérification ad-hoc (norme projet). Une entrée = un run réel.

## 2026-08-04 10:55 — launcher-chain-A-live-windows + gaialyzer-clean
- **Résultat** : PASS (preuves PC Windows transmises) + PASS cloud (Gaialyzer)
- **Commande / action** :
  - **A (PC Windows, preuves utilisateur)** : `Lancer-GaiaOpal-Avec-Ollama.bat` → `Ensure-Ollama.ps1` → `os.py native` → `gaia_opal.py`
    - venv `D:\Gaia\.venv` (Python 3.11) : PyQt6/fastapi/cv2 OK ; Ollama `:11434` HTTP 200
    - `boot_os()` : Kernel running → shutdown OK
    - Opal offscreen : 14 panels / 14 nav / switch OK
    - Live GUI : `os.py` PID 9100 → `gaia_opal.py` (PID 9760 + enfants) vivants ≥10s, pas de crash
  - **Cloud** : fix Gaialyzer (tombstone self-ref path + dangling CODE_PROJET + vocab `boot:gaia`) ; logs native `logs/opal_native.log` ; `Lancer-GaiaOpal.bat` écrit `logs/opal_boot.log`
- **Attendu** : chaîne bureau démarre ; Gaialyzer 0 failure / 0 warning
- **Observé** : chaîne A OK sur PC ; cloud `Gaialyzer` **clean True** (rel+abs) ; boot audit `{clean: True, failures: 0, warnings: 0}`
- **Erreurs** : (aucune bloquante) — keyring absent sur venv (fallback DPAPI/AES attendu)
- **Notes** : Priorité A validée. B (tag `v0.1-trust0-maj1`) et C (.exe) suivants. D = Mini-PC backend windows réel.

## 2026-08-03 22:06 — all-apps-display-humain
- **Résultat** : PASS
- **Commande / action** :
  - Humanisation globale : `format_user_result` / `format_user_detail` / `show_tool_result` dans `apps/base.py`
  - Panneaux : files, health, home, voice, vision, github, studio3d, dreams, agenda, terminal (+ network/mail déjà OK) ; Chat sans JSON brut
  - Fix collision `call_tool`/`ToolRegistry.call` avec kwargs `name=` (Studio 3D)
  - `pytest tests/` dont `test_all_apps_display.py`
- **Attendu** : aucune app n’affiche de JSON brut par défaut ; statut + détail lisibles
- **Observé** : **19 passed** ; health/agenda/github formatés ; studio3d accepte `name=` ; terminal option « Brut JSON »
- **Erreurs** : (aucune)
- **Notes** : Mail garde le bouton Brut pour le debug ; preview Opal alimentée.

## 2026-08-03 21:51 — network-panel-display-humain
- **Résultat** : PASS
- **Commande / action** :
  - Panneau Réseau : statuts humains (plus de JSON brut), lignes Wi‑Fi/BT enrichies, marqueur SSID connecté, refresh après actions, preview
  - `format_user_result` : Trust=0 / device BT / scan counts
  - `pytest tests/` dont `test_network_panel_display.py`
- **Attendu** : libellés lisibles ; Verret marqué ● ; Verret-TV-65 montre addr + connecte
- **Observé** : **16 passed** ; statut `Connecte a Verret (88%) [sim]` ; ligne `● Verret` ; BT `Verret-TV-65 [65:65:…] connecte · sync`
- **Erreurs** : (aucune)
- **Notes** : Affichage UI Opal validé offscreen (SIM).

## 2026-08-03 21:48 — trust0-bt-panel-3d-corrections
- **Résultat** : PASS
- **Commande / action** :
  - Corrections Trust=0 : `bt_* force` exige jeton HMAC ; panneau Réseau émet `issue_token` après Oui UI (Wi‑Fi + BT)
  - `_coerce_addr` résout aussi le nom friendly (`Verret-TV-65`) ; daemon CAD sans double `build_from_spec`
  - `pytest tests/` ; `scripts/bench_gaia_full.py` (SIM Verret + TV 65")
- **Attendu** : force BT sans jeton → `needs_confirm_token` ; force+token OK ; bench Verret vert
- **Observé** : **14 passed** ; bench **11 PASS / 0 FAIL / 2 SKIP** (~297 ms) ; `bt_pair_connect_validate` blocked=`needs_confirm_token` puis pair/connect OK
- **Erreurs** : (aucune)
- **Notes** : Re-test après correctifs Trust=0 UI/API (régression sécurité). SKIP image/STL inchangé (pas de torch/cadquery cloud).

## 2026-08-03 21:43 — bench-full-cuda-verret
- **Résultat** : PASS (cloud SIM) + SKIP deps GPU/CAD
- **Commande / action** :
  - `scripts/bench_gaia_full.py` (features+perf+CUDA status+3D status+Verret Wi‑Fi/BT)
  - Fixtures SIM : SSID `Verret`, BT `Verret-TV-65` (écran 65")
  - CUDA path dans `gaia_dreams_image` (float16 si GPU) ; `generate_from_spec` + `object_status` 3D
  - `pytest tests/` ; `Bench-Verret-Connections.bat` pour PC réel
- **Attendu** : hub OK ; statut CUDA/3D rapporté ; Wi‑Fi+BT Verret validés (SIM ou Windows)
- **Observé** : **11 PASS / 0 FAIL / 2 SKIP** (~288 ms) ; Verret Wi‑Fi connecté + BT pair/connect OK (SIM) ; image/STL SKIP (pas de torch/cadquery en cloud)
- **Erreurs** : (aucune)
- **Notes** : Sur PC RTX : installer `torch`+`diffusers` CUDA ; `cadquery`+`trimesh` pour STL ; lancer `Bench-Verret-Connections.bat` avec `GAIA_VERRET_WIFI_PASS`.

## 2026-08-03 21:37 — loops-correction-then-opti
- **Résultat** : PASS
- **Commande / action** :
  - **Boucle 1 (correction)** : `pytest tests/` → FAIL `wifi_connect force` sans jeton ; fix test + jetons Trust=0 ; SyntaxWarning `chat_history` / docstring supervisor
  - **Boucle 2 (optimisation)** : filtre ToolRegistry snake_case (154→124, noise 0) ; test qualité registry ; MAJ présentation
  - Re-run : `pytest tests/` ; `scripts/bench_features.py`
- **Attendu** : suite verte ; force Wi‑Fi exige jeton ; registry sans classes/typing
- **Observé** : **14 passed** ; bench **19/19 PASS** (~258 ms) ; tools=**124** ; scan ~150 ms
- **Erreurs** : (aucune)
- **Notes** : Boucle 1 = alignement tests sur Trust=0 (pas de régression sécurité). Boucle 2 = catalogue outils plus propre/rapide.

## 2026-08-03 21:19 — drop-web-8001
- **Résultat** : PASS
- **Commande / action** : Retrait UI web `:8001` ; `pytest tests/test_no_web_8001.py tests/test_review_fixes.py tests/test_apps_smoke.py` ; `python supervisor.py` / `smoke_test.py`
- **Attendu** : `supervisor.py` / `gaia_app.py` / smoke refusent (exit 2) sans `GAIA_ALLOW_WEB` ; Opal reste le chemin unique ; MCP sur 8765
- **Observé** : **12 passed** ; `supervisor.py` exit 2 « désactivé » ; `smoke_test.py` exit 2
- **Erreurs** : (aucune)
- **Notes** : Escape dev `GAIA_ALLOW_WEB=1` conservé. `Lancer-Supervisor.bat` redirige vers Opal.

## 2026-08-03 19:26 — bench-features-maj1-sim
- **Résultat** : PASS
- **Commande / action** : `PYTHONPATH=. GAIA_BASE=. GAIA_SIM=1 QT_QPA_PLATFORM=offscreen python3 scripts/bench_features.py --json /opt/cursor/artifacts/bench_features.json`
- **Attendu** : Couverture fonctionnelle SIM (registry, tools, wifi/bt Trust, mail tokens, confirm_tokens single-use, terminal trust=0, agent_loop, 14 panels Opal, oauth no-plaintext) → PASS
- **Observé** : **19/19 PASS** (0 FAIL, 0 SKIP), ~271 ms total ; tools=154 ; panels=14/14 ; wifi `needs_confirm_token` ; bt_scan n=6 ; bt_pair déjà appairé → `needs_confirm` ; mail draft_id + jeton ; Terminal bloque `confirm_send`/`force`
- **Erreurs** : (aucune)
- **Notes** : Script `scripts/bench_features.py` (Maj1). BT force sans HMAC encore (confirm interactif via `needs_confirm`). Bridges openship/crg/omniroute absents sur Maj1 → non couverts ici.

## 2026-08-03 19:35 — maj1-port-trust0-fixes-1-6
- **Résultat** : PASS
- **Commande / action** : Port depuis `cursor/gaia-os-apps-fonctionnel-4a04` (`6a24c1e`) vers branche `cursor/maj1-trust0-fixes-4a04` (base `Maj1`) ; `pytest tests/test_review_fixes.py tests/test_apps_smoke.py`
- **Attendu** :
  1. Mail `_extract_draft_id` top-level + nested ; token après Yes ; `confirm_send` sans jeton → `needs_confirm_token`
  2. Wi‑Fi Windows → `wifi_windows_failed` / `unavailable` (pas SIM ok)
  3. Terminal bloque mail/wifi/bt + `force`/`confirm_token` ; `os.getcwd` refusé
  4. OAuth refuse plaintext (`secret_store_fail` / RuntimeError)
  5. Entrypoint unique + `docs/ENTRYPOINTS.md` + bootstrap premier dans `gaia_opal.py` ; `os.py` attend enfant native
  6. Entrée TEST_LOG présente
- **Observé** : **9 passed** (`test_review_fixes` + `test_apps_smoke`)
- **Erreurs** : (aucune) — warning SyntaxWarning chat_history hors scope
- **Notes** : PR vers base `Maj1`

## 2026-08-03 02:21 — review-bugbot-security + fixes P0
- **Résultat** : PASS
- **Commande / action** :
  - Reproduction manuelle draft_id / `os.getcwd` via `call_tool`
  - Correctifs : `apps/mail/panel.py`, `apps/base.py`, `modules/network_devices.py`, `apps/terminal/panel.py`
  - `QT_QPA_PLATFORM=offscreen python3 -m pytest tests/test_review_fixes.py tests/test_network_bt_sim.py tests/test_apps_smoke.py -q`
- **Attendu** :
  - Bugbot : draft_id lisible ; Wi‑Fi Windows échec ≠ succès SIM
  - Security : `module.function` refusé ; Terminal bloque `force` / `confirm_send` / noms pointés
  - Régression : 7 tests verts
- **Observé** :
  - Avant fix : `draft_id` panneau = `None` (API top-level OK) ; `call_tool("os.getcwd")` → ok+/workspace
  - Après fix : **7 passed**
  - Rapport : `ANALYSE-FONCTIONNALITES.md`
- **Erreurs** : (aucune)
- **Notes** : Jetons HMAC `force`/`confirm_send` côté API encore backlog ; Mini-PC Windows non testé depuis cloud.

## 2026-07-30 21:39 — validation-finale-os-opal-sim
- **Résultat** : PASS
- **Commande / action** :
  - `GAIA_NET_BACKEND=sim python3 tests/test_network_bt_sim.py`
  - `QT_QPA_PLATFORM=offscreen python3 -m pytest tests/test_network_bt_sim.py tests/test_apps_smoke.py -q`
  - Batterie validateur custom (Wi‑Fi/BT force + 14 apps Opal + screenshots)
  - `ToolRegistry` scan après fix bootstrap kernel package
- **Attendu** :
  - Wi‑Fi scan ≥3 réseaux ; connect WPA sans mdp → `needs_confirm` ; force → ok+warning
  - BT scan/pair/sync/connect/disconnect OK en SIM
  - 14 apps Opal construisibles ; native = `gaia_opal.py`
  - Screenshots tuto générés
- **Observé** :
  - pytest : **4 passed**
  - wifi_scan count=5 backend=sim ; Guest-Open connect OK ; GaiaHome needs_confirm sans mdp
  - bt_scan count=5 ; pair/sync/connect/disconnect OK
  - Opal panels=14 ; ToolRegistry **136** outils (wifi_* + bt_* présents)
  - Captures : `/opt/cursor/artifacts/screenshots/` + `docs/tuto/`
- **Erreurs** : (aucune bloquante)
  - Crash Cube `QRectF` corrigé (`ui_cube.py`)
  - Ombre package `kernel/` via bootstrap corrigée
- **Notes** : Mini-PC 10.0.0.2 injoignable depuis cloud → backend **sim** obligatoire ici. Sur Windows Mini-PC, backend auto = `windows` (netsh / PowerShell).

## 2026-07-30 21:24 — apps-smoke + network-sim (agents A/B)
- **Résultat** : PASS
- **Commande / action** : tests agents après rebuild apps + backends
- **Attendu** : hub apps + wifi/bt sim
- **Observé** : Agent A `test_network_bt_sim` OK ; Agent B `test_apps_smoke` 3 passed
- **Erreurs** : (aucune)
- **Notes** : sources apps reconstruites depuis bytecode perdu
