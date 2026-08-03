# TEST_LOG — Gaia-OS / Gaia-Opal

Journal de vérification ad-hoc (norme projet). Une entrée = un run réel.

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
