# 🗺️ ROADMAP — Gaia-Supervisor
*Dernière MAJ : 2026-07-27 — état réel du projet (vérifié ad-hoc).*

Compagnon IA local offline-first (Trust=0). Serveur FastAPI (:8001) + app PyQt6 (.exe)
+ Ollama local (nemotron-nano:9b). Mini-PC = tête (10.0.0.2), cette machine = puissance
(10.0.0.1 via Ollama LAN). Norme commune : `gaia_common.py` + `CONVENTIONS.md`.

## ✅ DÉJÀ LIVRÉ (prouvé)
- Normalisation `gaia_common` appliquée à : supervisor, gaia_app, gaia_dreams,
  gaia_agents, gaia_coder, gaia_sim, image_rag (ollama_base dynamique, config 1 source).
- 9/9 onglets UI : Supervision, Domotique, Mémoire, Réseau, Agenda, Courriel, 💭 Rêves, 🧊 3D, Santé.
- Moteur 3D `gaia_3d.py` : LLM→JSON spec→CadQuery daemon chaud→STL (piece_51292.stl généré en réel).
- Revue subagent : bugs #2 (ntfy_topic DEFAULTS) + #3 (collision HD_OK) corrigés.
- Pont RJ45 bidirectionnel vérifié (Ollama 10.0.0.1 + 10.0.0.2 status 200).
- Clé USB `F:\gaia-setup.ps1` (auto IP+DNS+config+ping confirm+log historique).

## 🟢 P1 — Stabilisation (cette semaine)
- [ ] Token API local (`api_security.py` existe, à brancher) avant exposition mesh hors 127.0.0.1.
- [ ] Smoke-test ~30 lignes (health / run-stop / memory / 3D cube) exécutable avant chaque build .exe.
- [ ] `gaia_common.ollama_chat` : gestion d'erreur réseau + `num_ctx` configurable (pas codé en dur 2048).
- [ ] Rebuild .exe + test live mini-PC (via `F:\gaia-setup.ps1` admin).

## 🟡 P2 — Robustesse
- [ ] Migrer supervisor vers `ok()/err()` (commencer par endpoints consommés par gaia_app — 41 dicts nus restants).
- [ ] Découper supervisor en `APIRouter` par domaine (camera / memory / network / email).
- [ ] `gen_mjpeg` : interruption propre si client déconnecte (fuite de générateurs).
- [ ] Throttle QTimer quand onglet inactif (UX).

## 🔵 P3 — Fonctionnalités
- [ ] Face recognition live dans Supervision (M2 pas fini).
- [ ] Notifications desktop (intrusion / rappel).
- [ ] Offload intelligent : gros modèles sur puissance, petits sur mini-PC (gaia_mesh en place).
- [ ] Barre de statut live (ping mini-PC, Ollama, modèle actif).
- [ ] Rêve auto au démarrage de l'app.

## 🟣 P4 — Polish
- [ ] OAuth Microsoft (enregistrement user côté Microsoft — AADSTS50020 live.com).
- [ ] Mobile app dédiée.
- [ ] Skills manquantes (gaia-sim-reliability).

## Note dette technique (revue subagent 2026-07-27)
- supervisor = God module (1929 lignes, 81 endpoints) — à découper.
- Promesse "Trust=0 / sandbox 3D" : daemon isolé + timeout + JSON spec (pas de code LLM exécuté),
  mais pas un sandbox complet (subprocess pleins privilèges). Documenté honnêtement.
- Chemins `D:\Gaia\...` en dur : OK 1 machine, à passer par config pour le mesh 2-machines.
