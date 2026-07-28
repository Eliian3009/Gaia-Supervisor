# 📌 ETAT-PROJET — Gaia-Supervisor (source de vérité unique)

*Dernière MAJ : 2026-07-28 — vérifié ad-hoc (compilation + smoke-test live + build .exe).*
*Cette branche (`creation-3d`) est à jour sur `main` (merge du 28/07 : RJ45/USB PS5.1).*

> ⚠️ Les anciens `ROADMAP*.md` / `*-ROADMAP.md` / `VERIFICATION-ROADMAP.md` étaient
> désynchronisés (certains disaient « M6 non fait » alors que le .exe est buildé,
> d'autres « HLS bloqué » alors que Phase 1/MJPEG sont livrés). **L'état ci-dessous fait
> foi.** À terme, supprimer les doublons pour éviter la dérive.

## ✅ LIVRÉ et VÉRIFIÉ (preuves réelles)
| # | Fonctionnalité | Preuve | Build .exe |
|---|----------------|--------|-----------|
| M1 | Supervision caméra + vision (MJPEG) | serveur UP, 8/8 benchmark | ✅ |
| M2 | Reco faciale (Eliian, score 1.00) | embedding vérifié | ✅ |
| Phase 1 | Reco dans supervisor (skip frames sombres) | webcam lum 106, 2 visages | ✅ |
| M3 | Voix STT/TTS local (faster-whisper + Piper FR) | TTS 4.1s, STT « Bonjour je m'appelle Elian » | ✅ |
| M4 | Agent quotidien (agenda + présence) | PresenceTracker enter/leave, agenda 13 entrées | ✅ |
| M6 | App PyQt6 `.exe` (10 panneaux + Cube 3D) | **build PyInstaller OK 28/07**, déployé `D:\Gaia\bin\Gaia-Supervisor.exe`, smoke-test GUI GREEN | ✅ **FAIT** |

**Preuve run du 28/07** : `smoke_test.py` → **6/6 PASS** (`/api/health`, `/status`, `/run`,
`/memory`, `/api/3d/generate` → STL réel `D:\Gaia\models\`). `py_compile` de tous les `.py`
→ EXIT 0. `.exe` déployé se lance (GUI ouverte, garde-fou port 8001 respecté).

## 🧱 Architecture réelle (code inspecté)
- `supervisor.py` — FastAPI, **84 endpoints** `/api/*` (God module, à découper en APIRouter par vague).
- `gaia_app.py` — PyQt6, **10 panneaux** (Supervision, Domotique, Mémoire, Réseau, Agenda,
  Courriel, Santé, Rêves, 3D, Cube cinématique `ui_cube.py`).
- `core/` : `gaia_common` (config 1 source), `memory_store`, `rag_judge`, `security_utils`, etc.
- `modules/` : 30 modules (face, voice, daily_agent, gaia_3d, gaia_dreams_image, oauth_qr,
  gaia_offload, gaia_notify, domotic, network_devices, email_client, …).
- Norme : `bootstrap.py` injecte `core/`+`modules/` dans `sys.path` (résout PyInstaller `_MEIPASS`).

## ⏳ RESTE À FAIRE (réel, non bloqué par matériel)
- [ ] **OAuth Microsoft (mail)** : `oauth_qr.py` est prêt (PKCE/QR), mais l'app Microsoft
      doit être créée de ton côté (AADSTS50020 live.com). Je branche ensuite.
- [ ] **Brancher présence → notif** : `daily_agent.PresenceTracker` (enter/leave OK) pas
      encore relié à `gaia_notify` (ntfy/desktop).
- [ ] **Mode veille caméra** : économie CPU quand personne (pas implémenté).
- [ ] **Découpage `supervisor.py`** : 84 endpoints en dicts nus → APIRouter par vague.
- [ ] **Chemins `D:\Gaia\...`** → passer par `gaia_common.GAIA_BASE` pour le mesh 2 machines.
- [ ] **Reconnexion FFmpeg auto** si le pipe meurt (aujourd'hui : pas de relance).
- [ ] **Polish UX** : overlay bbox visages sur flux + bouton « Enregistrer Eliian » dans l'UI.
- [ ] **Fuite `PYTHONPATH` Hermes** : documenter `PYTHONPATH=` (cv2 5.0 vs venv 4.9).

## 🟡 REPORTÉ (matériel)
- [ ] **M5 Multi-caméra** : 1 seule caméra (`UVC HD Camera`). MediaMTX en standby.

## 🔧 ENV / BUILD
- Venv : `D:\Gaia\.venv` (cv2 4.9.0.80, PyInstaller 6.21). Lancer avec `PYTHONPATH=` pour
  éviter la fuite cv2 5.0 du venv Hermes.
- Build : `build_exe_folder.spec` (one-folder) → `dist/Gaia-Supervisor/` → `deploy_exe.py`
  copie dans `D:\Gaia\bin\` + raccourci Startup. ⚠️ `deploy_exe.py` copie à plat dans `bin/`
  (pas dans `bin/Gaia-Supervisor/`) — fonctionnel mais à noter.
- Serveur refuse le port 8001 déjà pris (pas d'auto-kill). PID affiché → tuer manuellement.

## 📁 Fichiers (à nettoyer)
`ROADMAP.md` (pointeur), `ETAT-PROJET.md` (celui-ci), `README.md`, `CONVENTIONS.md`,
`ROADMAP-REMAINING.md` (stale), `VERIFICATION-ROADMAP.md` (stale),
`M3-M4-M6-ROADMAP.md` (stale), `PHASE1-ROADMAP.md` (stale), `ROADMAP-M1-M10.md`.
