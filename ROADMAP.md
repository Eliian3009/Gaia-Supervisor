# 🗺️ ROADMAP — Gaia-Supervisor
*Dernière MAJ : 2026-07-27 — état réel du projet (vérifié ad-hoc, commits e92d8bd → 9a88193).*

Compagnon IA local offline-first (Trust=0). Serveur FastAPI (:8001) + app PyQt6 (.exe)
+ Ollama local (nemotron-nano:9b). Mini-PC = tête (10.0.0.2), cette machine = puissance
(10.0.0.1 via Ollama LAN). Norme commune : `gaia_common.py` + `CONVENTIONS.md`.

## ✅ DÉJÀ LIVRÉ (prouvé ad-hoc)
- Normalisation `gaia_common` appliquée à : supervisor, gaia_app, gaia_dreams,
  gaia_agents, gaia_coder, gaia_sim, image_rag (ollama_base dynamique, config 1 source).
- 9/9 onglets UI : Supervision, Domotique, Mémoire, Réseau, Agenda, Courriel, 💭 Rêves, 🧊 3D, Santé.
- Moteur 3D `gaia_3d.py` : LLM→JSON spec→CadQuery daemon chaud→STL (piece_51292.stl généré en réel).
- Illustration rêve `gaia_dreams_image.py` : SD-Turbo → PNG (dream_1785167036.png réel).
- Galerie des rêves illustrés dans PanelReves (P3#4).
- Revue subagent : bugs #2 (ntfy_topic DEFAULTS) + #3 (collision HD_OK) corrigés.
- Pont RJ45 bidirectionnel vérifié (Ollama 10.0.0.1 + 10.0.0.2 status 200).
- Clé USB `F:\gaia-setup.ps1` (auto IP+DNS+config+ping confirm+log historique).

## ✅ P2 — Robustesse (FAIT, commit bc0b273)
- [x] `gen_mjpeg` : arrêt propre si client déconnecte (async + is_disconnected).
- [x] Throttle QTimer onglets inactifs (Santé/Réseau/Mémoire/Courriel, guard isVisible).
- [x] `/api/status/full` + `/api/health` → `gc.ok()/gc.err()` (norme, 1re vague).

## ✅ P3 — Fonctionnalités (FAIT, commits e36e15c / c19f8b8 / 9a88193)
- [x] Barre de statut live (modèle / Ollama / mini-PC) — `_update_status` + `/api/status`.
- [x] Rêve auto au démarrage de l'app.
- [x] Illustration du rêve par image (P3 bonus, SD-Turbo).
- [x] Galerie des rêves illustrés (P3#4).
- [x] Notifications desktop/ntfy via `gaia_notify` (P3#2 : /api/notify + auto-intrusion).
- [x] Offload intelligent `gaia_offload.py` (P3#3 : routage puissance↔tête + /api/offload/status).
- [x] Face recognition live dans PanelSante (P3#1 : label + timer 5s poll /api/faces).

## 🟣 P4 — Polish (en cours)
- [x] Skills `gaia-sim-reliability` (déjà présent — harness gaia_sim.py documenté).
- [ ] **OAuth Microsoft** — bloquant externe : tu dois créer l'app côté Microsoft
      (AADSTS50020 live.com). À faire de ton côté, je branche ensuite.
- [ ] **Mobile app dédiée** — nouveau projet conséquent (UI similaire + accès hors-réseau
      via Tailscale). À planifier si tu valides.

## 🟢 P1 — Stabilisation (FAIT, cf. commits 286d896 / a315a94)
- [x] Token API local (`api_security.py` + middleware `X-Gaia-Token`, désactivé si `GAIA_API_TOKEN` vide, mesh-safe).
- [x] Smoke-test (`smoke_test.py` : health/status/run-stop/memory/3d cube).
- [ ] `gaia_common.ollama_chat` : gestion erreur réseau + `num_ctx` configurable. *(RESTANT)*
- [ ] Rebuild .exe + test live mini-PC (via clé USB `Link-MiniPC.ps1` admin). *(RESTANT — M6)*

## Note dette technique (revue subagent 2026-07-27 + M0 28/07)
- supervisor = God module (~2070 lignes, 80+ endpoints) — découpage APIRouter repoussé
  (risque de casser l'app ; à faire par vague de endpoints UI).
- ~140 endpoints encore en dicts nus (JSONResponse) — migrés au cas par cas vers ok/err.
- Promesse "Trust=0 / sandbox 3D" : daemon isolé + timeout + JSON spec (pas de code LLM
  exécuté), mais pas un sandbox complet (subprocess pleins privilèges). Documenté.
- Chemins `D:\Gaia\...` en dur : OK 1 machine, à passer par config pour le mesh 2-machines.
- M0 (28/07) : capture FFmpeg refactée en reader avec **reconnexion auto** (max 5 tentatives,
  backoff) + garde-fou `core/env_guard.py` (cv2 4.9, fuite PYTHONPATH). Aucun endpoint cassé.
