# Boucle de relecture — Gaia-Opal

**Généré :** 2026-08-04 20:33 UTC  
**Script :** `scripts/review_loop.py`  
**Syntaxe :** 15/15 fichiers critiques  
**Tests headless :** 2/2  

## Findings

| Sévérité | Domaine | Détail |
|----------|---------|--------|
| 🟠 | convention | chemin D:\Gaia en dur `core/gaia_common.py` |
| 🟠 | doublon UI | ui/main_window.py (6 panneaux) et gaia_opal.py (21 apps) coexistent — documenter dépréciation ui/main_window `ui/main_window.py` |
| 🟠 | legacy | gaia_app.py, gaia_opal_panels.py, supervisor web — candidats suppression v1.1 |
| 🟡 | i18n | identity hardcodée « Julien · offline companion » — devrait lire gaia.json `gaia_opal.py` |
| 🟡 | i18n FR | appaire → appairé `apps/network/panel.py` |
| 🟡 | i18n FR | reseaux → réseaux `modules/network_devices.py` |
| 🟡 | i18n FR | reseaux → réseaux `supervisor.py` |
| 🟡 | mail | OAuth Microsoft (oauth_qr.py) non branché UI — prévu v1.1 `modules/oauth_qr.py` |
| 🟡 | tests | test_apps_smoke.py requiert PyQt6 — skip en CI Linux sans display `tests/test_apps_smoke.py` |
| 🟢 | Trust=0 | confirm_tokens + recovery forçage réseau en place `core/confirm_tokens.py` |
| 🟢 | architecture | boot kernel présent (OK) `gaia_opal.py` |
| 🟢 | sécurité | supervisor.py désactivé par défaut (OK) `supervisor.py` |
| 🟢 | tests | test_network_bt_sim PASS |
| 🟢 | tests | test_opal_plan (headless) PASS |

## Prochaine itération

1. Corriger les 🔴 puis 🟠
2. Relancer : `python scripts/review_loop.py`
3. Relecture cloud optionnelle : `python review_full_run.py` (Nemotron)
4. Tests GUI Windows : `tests/test_apps_smoke.py` (PyQt6)

## Phases boucle O-R-A-V (relecture agentique)

| Phase | Action | Outil |
|-------|--------|-------|
| Observer | `review_loop.py` + tests | local |
| Raisonner | trier findings, prioriser P0 | humain / LLM |
| Agir | correctifs ciblés | apply_review.py / manuel |
| Vérifier | re-run boucle + tag si green | CI / Windows |
