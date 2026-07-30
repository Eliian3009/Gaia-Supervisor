# 🗺️ Feuille de route — Ga-ia OS / Gaia-Opal

*Créée : 2026-07-30 — basée sur la branche `feat/scripts-modules-mistral` (HEAD `306fb41`).*  
*Repo : [Eliian3009/Gaia-Supervisor](https://github.com/Eliian3009/Gaia-Supervisor.git)*  
*Source de vérité code : cette branche (pas encore mergée dans `main`).*

---

## 📍 Qu’est-ce que c’est

| Couche | Rôle | Point d’entrée |
|--------|------|----------------|
| **Gaia-OS** | Noyau système (boot, services, bus, IPC, audit) | `os.py` + `kernel/` |
| **Gaia-Opal** | UI desktop native 3 panneaux (sidebar / centre / preview) | `gaia_opal.py` |
| **GaiaChat** | Conversation + ToolRegistry (133 outils, 14 cats) | `gaia_chat.py` |
| **Supervisor** | Backend FastAPI (caméra, voix, mémoire, API) | `supervisor.py` |

Boot OS : `INIT → MOUNT → START → READY` via `kernel/boot.py`.  
Thèmes Opal : Claude Sepia · Gaia Crystal · Ga-ia Violet.

---

## ✅ Déjà posé (branche `feat/scripts-modules-mistral`)

| Bloc | État | Preuve / fichiers |
|------|------|-------------------|
| Kernel Gaia-OS v0.1 | Code présent | `kernel/` (boot, eventbus, ipc, service, audit, node, tool, vault…) |
| Entrée `os.py` | Code présent | start / web / native / audit / status / stop |
| Gaia-Opal shell UI | Code présent | layout + 3 thèmes + Proto1 PDF |
| GaiaChat | Code présent | panneau réel branché dans Opal |
| Cube (home) | Réutilisé | `ui_cube.CubeHome` dans Opal |
| M1–M4, M6 mémoire, M6 .exe | Livrés (socle) | `ETAT-PROJET.md` |
| M7 présence | Intégré côté supervisor | `presence.py` + thread scan |
| M14 O-R-A-V + standardizer | Modules présents | `agent_loop`, `auto_eval`, `gaia_standardizer` |
| Modules M10–M20 | Squelettes / impl partiels | mcp_*, vision_engine, creative, profiles, telemetry… |

---

## ⏳ En attente — Vague A (stabiliser OS + Opal)

Objectif : faire tourner **Gaia-OS + Opal** de bout en bout, sans placeholders.

| # | Tâche | Détail | Critère done |
|---|-------|--------|--------------|
| A1 | **Audit boot OS** | `python os.py audit` → Gaialyzer clean | 0 failure critique |
| A2 | **Boot réel** | `python os.py start` : kernel READY + web :8001 + app | rapport boot vert |
| A3 | **Pointer Opal comme native** | `os.py` lance `gaia_opal.py` (aujourd’hui : `gaia_app.py`) | Opal = UI par défaut |
| A4 | **Intégrer panneaux Opal** | Remplacer `PlaceholderPanel` (Fichiers, Terminal, Agenda, Réseau, Courriel, 3D, Rêves, Santé, GitHub) par panneaux réels / wrappers `gaia_app` | 11/11 nav non-placeholder |
| A5 | **Cluster indicator live** | Ping mesh / Ollama / mini-PC dans la sidebar | statut réel, pas stub |
| A6 | **Preview pane utile** | Afficher flux cam / résultat outil / STL | contenu dynamique |
| A7 | **Vérif ad-hoc + `TEST_LOG.md`** | Boot + Opal + Chat tool call | PASS documenté |

**Ordre A** : A1 → A2 → A3 → A7 → A4 → A5 → A6

---

## ⏳ En attente — Vague B (jalons bloquants M7→M14)

D’après `ROADMAP.md` sur la branche (prochaines actions immédiates).

| # | Milestone | Tâche | Bloqueur |
|---|-----------|-------|----------|
| B1 | **M7** | Vérifier présence→ntfy en live (enter/leave/inconnu) | Mini-PC + caméra |
| B2 | **M8** | Valider mesh discovery (`gaia_mesh` + `nodes.json`) sur RJ45 réel | Lien 10.0.0.x |
| B3 | **M9** | Bootstrap clé USB admin (`gaia-setup.ps1`) non-bloquant | Mini-PC + clé F: |
| B4 | **M10** | MCP Server sur Puissance (`rag_search`, `generate_response`, `evaluate_answer`, `face_recognize`) | FastMCP + secret |
| B5 | **M14** | Brancher `agent_loop` + `auto_eval` dans supervisor (thread autonomie) | M10 + M7 |
| B6 | Skills | Finaliser `gaia-context-management` (M20) + `gaia-narrative-creative` (M18) | notebook |

**Ordre B** : B1 → B2 → B3 → B4 → B5 → B6

---

## 📋 À prévoir — Vague C (M11→M15 autonomie / deploy)

| # | Milestone | Contenu |
|---|-----------|---------|
| C1 | **M11** | Télémétrie (`telemetry.py`) + `/api/telemetry` + log structuré |
| C2 | **M12** | Backup vault/config (Git + clé USB) + state session |
| C3 | **M13** | Multi-profils (`profiles.py`) + switch API + isolation RAG |
| C4 | **M15** | .exe one-file Opal + OTA Releases + `start_gaia.bat` |

---

## 📋 À prévoir — Vague D (M16→M20 scaling & différenciation)

| # | Milestone | Contenu |
|---|-----------|---------|
| D1 | **M16** | Mesh 3 nœuds (Puissance / Mini-PC / Écran tactile) |
| D2 | **M17** | Vision avancée (YOLO + gemma4 + résumé vidéo) |
| D3 | **M18** | Narratif / mondes persistants (`creative.py`) |
| D4 | **M19** | Prompts contractuels auto-améliorants |
| D5 | **M20** | Budget tokens + veille circadienne + énergie |

---

## 🟡 Reporté / bloqueur externe

| Item | Motif |
|------|-------|
| M5 multi-cam / domotique | 1 seule caméra USB |
| OAuth Microsoft mail | App AAD à créer de ton côté |
| Validation Mini-PC réelle (B2/B3) | Accès machine physique |

---

## 📌 Prochaine session concrète

1. **A1–A2** — Audit + boot Gaia-OS sur `feat/scripts-modules-mistral`  
2. **A3** — `os.py native` → `gaia_opal.py`  
3. **A4 partiel** — brancher Agenda + Santé + 3D (déjà dans `gaia_app`) dans Opal  
4. Journal `TEST_LOG.md` + commit sur branche dédiée  

Branche de travail recommandée : partir de `feat/scripts-modules-mistral`  
(ex. `cursor/gaia-os-opal-stabiliser-4a04`), pas de `main` (OS/Opal absents de `main`).

---

## 📁 Fichiers de suivi (sur la branche Opal)

| Fichier | Rôle |
|---------|------|
| `FEUILLE-DE-ROUTE.md` | **ce fichier** — plan d’action agent OS/Opal |
| `ETAT-PROJET.md` | état livré vérifié (socle M1–M6) |
| `ROADMAP.md` | M1–M20 détaillé (thèmes + dépendances) |
| `ROADMAP-M1-M20.md` | vision milestones courte |
| `Gaia-Opal-Proto1-Variantes.pdf` | maquettes thèmes |
| `os.py` / `kernel/` / `gaia_opal.py` / `gaia_chat.py` | code OS + UI |
