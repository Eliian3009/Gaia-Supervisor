# 🗺️ Feuille de route agent — Gaia-Supervisor

*Créée : 2026-07-30 — consolidation de `ROADMAP-REMAINING.md`, `README.md`, `ROADMAP.md`.*  
*Source de vérité pour l’ordre d’exécution des prochaines sessions.*

---

## 📍 Où on en est

| Milestone | État | Preuve |
|-----------|------|--------|
| **M1** Flux MJPEG + UI | ✅ Livré | 8/8 benchmark |
| **M2** Reco faciale (Eliian) | ✅ Livré | score 1.00 |
| **Phase 1** Reco dans supervisor | ✅ Livré | lum 106, 2 visages |
| **M3** Voix (whisper + piper) | ✅ Livré | TTS 4.1s, STT OK |
| **M4** Agent quotidien | ✅ Livré | PresenceTracker + agenda |
| **M5** Multi-caméra | ⏳ Reporté | 1 seule caméra USB |
| **M6** Mémoire / RAG vault | 📋 À faire | index vault à brancher |
| **M7–M10** Proactif → Companion | 📋 Planifié | après M6 |

Cœur fonctionnel = **vert**. Suite = polish UX + robustesse + M6 app/.exe, puis milestones longs.

---

## 🎯 Vague 1 — Immédiat (pas de bloqueur matériel)

### 1.1 Polish UX (impact visuel immédiat)
| # | Tâche | Fichiers / zone | Critère de done |
|---|-------|-----------------|-----------------|
| U1 | Overlay boîtes visages (bbox + nom) sur le flux | `supervisor.py` + `static/` | bbox dessinées sur MJPEG / canvas |
| U2 | Bouton « Enregistrer Eliian » dans l’UI | UI Hermes | enregistre sans script ad-hoc |
| U3 | Historique présence (`presence.jsonl` → UI) | UI + route API | journal consultable |
| U4 | Timeline agenda dans l’UI | UI Agenda | plus seulement l’API |

### 1.2 Polish robustesse
| # | Tâche | Critère de done |
|---|-------|-----------------|
| R1 | Reconnexion FFmpeg auto si le pipe meurt | relance sans restart serveur |
| R2 | Documenter / fixer fuite `PYTHONPATH` Hermes (cv2 5.0) | venv Gaia propre documenté |
| R3 | FPS réel affiché (pas seulement rAF) | compteur img/s fiable |

### 1.3 Brancher ce qui existe déjà
| # | Tâche | Notes |
|---|-------|-------|
| B1 | Présence M4 → notif (`gaia_notify` / ntfy) | enter / leave |
| B2 | Mode veille caméra (économie CPU si personne) | timer + motion |
| B3 | Token API local (`api_security.py`) | avant exposition mesh |

**Ordre Vague 1** : U1 → U2 → R1 → B1 → U3 → U4 → R2 → R3 → B2 → B3

---

## 🎯 Vague 2 — Desktop & mémoire

### 2.1 App PyQt6 / .exe (objectif « logiciel avec GUI »)
| # | Tâche | Critère de done |
|---|-------|-----------------|
| Q1 | Nettoyer / simplifier `gaia_app.py` | onglets stables, pas de crash close |
| Q2 | Onglets Supervision (reco live) + Voix (M3) + Agenda (M4) | données réelles via API |
| Q3 | Build `.exe` (`deploy_exe.py` / PyInstaller) | lance hors venv |
| Q4 | Smoke-test avant chaque build | `smoke_test.py` ~30 lignes vert |
| Q5 | Test Windows (icône, barre des tâches) | vérif ad-hoc manuelle |

### 2.2 Mémoire & RAG (M6 roadmap README)
| # | Tâche | Critère de done |
|---|-------|-----------------|
| M6a | Ré-indexer vault `D:\Gaia\memory_vault` | RAG répond sur notes locales |
| M6b | Cache embeddings connus (faces) | pas de recalcul chaque frame |
| M6c | Thread TTS non-bloquant | `sd.wait()` hors thread reco |

**Ordre Vague 2** : Q1 → Q4 → Q2 → Q3 → Q5 → M6a → M6b → M6c

---

## 🎯 Vague 3 — Bloqueurs externes / matériel

| # | Tâche | Bloqueur | Action côté agent |
|---|-------|----------|-------------------|
| X1 | **M5 Multi-caméra** | 2e caméra USB absente | Préparer routes `/video_feed?cam=N` + MediaMTX ; activer dès branchement |
| X2 | **OAuth Microsoft** (mail) | App AAD à créer par toi | Brancher dès credentials fournis |
| X3 | **GPU whisper** (`device=cuda`) | RTX dispo sur poste puissance | Activer si CUDA détectée |
| X4 | **Mobile / Tailscale** (M10 partiel) | Validation produit | Ne pas démarrer sans OK explicite |

---

## 🎯 Vague 4 — À prévoir (M7 → M10)

| Milestone | Contenu | Dépend de |
|-----------|---------|-----------|
| **M7** Présence proactive & alertes | moteur de règles JSON, résumé journée | M4 + B1 |
| **M8** Multi-modalité & documents | PDF / photos / Docling → RAG | M6a |
| **M9** Sécurité défensive | audit accès, verrouillage cam, Trust=0 audité | B3 |
| **M10** Companion unifié | une UI orchestre tout + accès Tailscale | M6–M9 + Q3 |

---

## ✅ Tests & qualité (transversal, à chaque vague)

- [ ] Suite `pytest` / Docker (`tests/run.sh`) remplaçant les scripts `%TEMP%/hermes-verify-*`
- [ ] Journal `TEST_LOG.md` à la racine après chaque vérif (PASS/FAIL/SKIP + preuve)
- [ ] Benchmark latence M3/M4 (STT/TTS, agenda)
- [ ] Hook pre-commit local (optionnel) avant push
- [ ] Auditer Trust=0 : micro/agenda = DONNÉES, jamais instruction

---

## 🚫 Hors scope tant que non validé

- App mobile dédiée (nouveau projet)
- Découpage massif `supervisor.py` en APIRouter (dette connue, risque de casse)
- Domotique Home Assistant / n8n (optionnel, après M5)

---

## 📌 Prochaine session concrète (démarrage immédiat)

1. **U1** — Overlay bbox + nom sur le flux vidéo  
2. **U2** — Bouton enregistrer visage dans l’UI  
3. **R1** — Reconnexion FFmpeg auto  
4. Commit + push + vérif ad-hoc documentée dans `TEST_LOG.md`

---

## 📁 Fichiers de suivi

| Fichier | Rôle |
|---------|------|
| `FEUILLE-DE-ROUTE.md` | **ce fichier** — plan d’action agent |
| `ROADMAP-REMAINING.md` | détail reste à faire + polish (28/07) |
| `ROADMAP.md` | vision P1–P4 / dette technique |
| `ROADMAP-M1-M10.md` | vision long terme milestones |
| `README.md` | état public du projet |
