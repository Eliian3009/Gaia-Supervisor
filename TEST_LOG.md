# TEST_LOG — Gaia-OS / Opal

## 2026-07-30 21:24 — network_sim_wifi_bt
- **Résultat** : PASS
- **Commande / action** : `GAIA_NET_SIM=1 python3 tests/test_network_sim.py`
- **Attendu** : scan/connect/disconnect Wi‑Fi + pair/connect/sync/disconnect BT + force needs_confirm
- **Observé** : 20/20 PASS
- **Erreurs** : (aucune)
- **Notes** : Mini-PC 10.0.0.2 injoignable depuis cloud → SIM obligatoire ici. Backend réel Windows = netsh sans `GAIA_NET_SIM`.

## 2026-07-30 21:24 — opal_apps_load
- **Résultat** : PASS
- **Commande / action** : `QT_QPA_PLATFORM=offscreen` load `apps.registry` + `GaiaOpalWindow`
- **Attendu** : 14 apps instanciées sans exception
- **Observé** : 14/14 OK (cube, chat, files, terminal, agenda, network, mail, studio3d, dreams, health, github, vision, voice, home)
- **Erreurs** : (aucune)
- **Notes** : Fix `GithubPanel` nom de classe ; Fix `QRectF` import ui_cube.

## 2026-07-30 21:24 — os_audit
- **Résultat** : PASS
- **Commande / action** : `python3 os.py audit`
- **Attendu** : Gaialyzer OK
- **Observé** : exit 0, WARN module boot/gaia.py sans entrée vocab (non bloquant)
- **Erreurs** : (aucune)
- **Notes** : native pointe désormais `gaia_opal.py`.

## 2026-07-30 21:24 — screenshots_tuto
- **Résultat** : PASS
- **Commande / action** : grab() Opal hub + apps → `/opt/cursor/artifacts/screenshots/`
- **Attendu** : captures hub, réseau Wi‑Fi/BT, agenda, terminal, santé, voix, vision, home
- **Observé** : 9 PNG générés ; Wi‑Fi liste 6 SSID SIM visibles
- **Erreurs** : (aucune)
- **Notes** : tuto `docs/TUTO-GAIA-OS-OPAL.md`
