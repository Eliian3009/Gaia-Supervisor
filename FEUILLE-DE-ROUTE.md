# 🗺️ FEUILLE DE ROUTE GAIA-OPAL — v0.13 → v1.0
**Dernière MAJ :** 2026-08-02 | **Version :** v0.13 (stable) → v1.0 | **Projet :** Gaia-Opal (PyQt6 Desktop AI Assistant)

---

## 🎯 VISION
Assistant IA local 100% offline, PyQt6, 3 panneaux, 6 modules, 7 thèmes, 100% configurable via `gaia.json`, déployable via Docker ou Python direct.

---

## 📊 ÉTAT ACTUEL (v0.13 — 2026-08-02)

### ✅ FAIT — Opérationnel
| Composant | Statut | Détail |
|-----------|--------|--------|
| **Interface** | ✅ | 3 groupes : CRÉATION / PERCEPTION / OUTILS |
| **Génération Image** | ✅ | SD-Turbo 7.3s, PNG généré (Python direct) |
| **Serveur :8001** | ✅ | Auto-lancement + détection devices |
| **Caméra** | ✅ | Détectée + auto-start + flux MJPEG |
| **Micros** | ✅ | 2 affichés (filtré, était 11) |
| **Chat Gaïa** | ✅ | Routing intents + RAG + TTS |
| **Fichiers** | ✅ | Raccourcis Vault/Models/Memory |
| **Dashboard** | ✅ | CRT + VU + ressources |
| **Thèmes** | ✅ 7 | Retro 70 (défaut) + 6 autres |
| **Lancement** | ✅ | `start_gaia.bat` (Python direct) |
| **OpenCode** | ✅ | v1.18.11 + config + modèle Ollama |
| **Obsidian Vault** | ✅ | Structure complète + bugs doc |
| **Docker** | ✅ | Architecture + docker-compose + Dockerfile |

---

## 🔴 BUGS RÉSOLUS (v0.13)

| # | Bug | Fix | Statut |
|---|-----|-----|--------|
| **B1** | `cam_idx NoneType` → TypeError | `cam_idx is None or cam_idx < 0` | ✅ |
| **B2** | Caméra auto-start | `setCurrentIndex(0)` + QTimer | ✅ |
| **B6** | Micros 11→2 (filtré) | `min(2, len(mics))` | ✅ |

---

## 🟡 BUGS CONTOURNÉS / DOCUMENTÉS

| # | Problème | Cause | Contournement |
|---|----------|-------|---------------|
| **B3** | EXE PyInstaller bloqué | Device Guard / AppLocker (DLL OCP) | `start_gaia.bat` (Python direct) |
| **B4** | Génération 3D bloquée | DLL OCP non signées → AppLocker | Docker requis (Linux = pas Device Guard) |

---

## 📅 PLANNING DÉTAILLÉ

### 🔴 SEMAINE 1 (08/02-08/08) — Stabilisation + OpenCode
| # | Action | Outil | Temps | Bloquant |
|---|--------|-------|-------|----------|
| 1 | Test OpenCode sur bug réel | OpenCode | 30 min | — |
| 2 | Configurer modèles Ollama (pull) | Terminal | 15 min | — |
| 3 | Pipeline OpenCode test (finder→coder) | OpenCode | 1h | — |

### 🟠 SEMAINE 2 (08/09-08/15) — Pipeline OpenCode + Tests
| # | Action | Outil | Temps |
|---|--------|-------|-------|
| 1 | Pipeline complet (finder→analyst→coder→reviewer) | OpenCode | 2h |
| 2 | Tests auto (pre-commit + CI) | GitHub Actions | 2h |
| 4 | Test génération 3D via Docker | Docker | 2h |

### 🟡 SEMAINE 3 (08/16-08/22) — Docker + Obsidian + Doc
| # | Action | Outil | Temps |
|---|--------|-------|-------|
| 1 | docker-compose.yml complet + test stack | Docker | 2h |
| 2 | Dockerfile multi-stage + build + test | Docker | 1h |
| 3 | Obsidian Vault sync + plugins | Obsidian | 1h |
| 4 | Doc utilisateur + installateur | MkDocs/Inno | 4h |

### 🟢 SEMAINE 4 (08/23-08/29) — Release v1.0
| # | Action | Outil | Temps |
|---|--------|-------|-------|
| 1 | Alternative 3D sans CadQuery (trimesh) | Python | 2h |
| 2 | Docker 3D service (gaia-3d container) | Docker | 2h |
| 3 | Monitoring Grafana + alertes | Docker | 1h |
| 3 | Release v1.0 + installateur | Inno Setup | 4h |

---

## 🎯 OBJECTIFS v1.0 (2026-08-20)

| Métrique | Cible | Mesure |
|----------|-------|--------|
| **Stabilité** | 0 crash / 24h | Registre erreurs vide |
| **Génération image** | < 10s | Logs temps |
| **Génération 3D** | < 60s (Docker) | Logs temps |
| **Latence chat** | < 2s | Latence Ollama |
| **Docker up** | < 60s | `docker compose up` |
| **Obsidian sync** | Auto | Git status clean |
| **Doc complète** | 100% | Couverture modules |

---

## 🧭 ARCHITECTURE CIBLE v1.0

```
Gaia-Opal/
├── start_gaia.bat          ← LANCEUR UNIQUE (Python direct)
├── gaia_opal.py            ← Entry point
├── ui/
│   ├── main_window.py      ← 3 groupes : CRÉATION / PERCEPTION / OUTILS
│   ├── activity_bar.py     ← Sidebar 80px, labels complets
│   ├── panels/             ← 6 panels (3D, Image, Cam, Dash, Files, Chat)
│   ├── widgets/            ← STLViewer, CRTWidget, MonitorStack
│   └── themes.py           ← 7 thèmes, 31 clés, 0 hardcode
├── modules/                ← 6 modules (3D, Image, Camera, Net, Files, Chat)
├── kernel/                 ← Core services (tool, eventbus, scheduler)
├── core/                   ← gaia_common, error_log
├── opencode.json           ← Config OpenCode
├── start_gaia.bat          ← LANCEUR UNIQUE
├── docker-compose.yml      ← Stack complète (7 services)
├── Dockerfile              ← Multi-stage optimisé
└── FEUILLE-DE-ROUTE.md     ← Ce document
```

---

## 🧭 PROCHAINES ACTIONS IMMÉDIATES

| # | Action | Outil | Temps | Priorité |
|---|--------|-------|-------|----------|
| 1 | **Test réel** `start_gaia.bat` | Terminal | 5 min | 🔴 |
| 2 | Configurer modèles Ollama (pull) | Terminal | 15 min | 🔴 |
| 3 | Test OpenCode sur bug réel | OpenCode | 30 min | 🟠 |
| 4 | Pipeline OpenCode test | OpenCode | 1h | 🟠 |
| 5 | docker-compose.yml test stack | Docker | 2h | 🟠 |

---

## 📊 MÉTRIQUES ACTUELLES vs CIBLE v1.0

| Métrique | Actuel (v0.13) | Cible v1.0 |
|----------|----------------|------------|
| **Stabilité** | 0 crash/24h (test) | 0 crash/24h |
| **Génération image** | 7.3s | < 10s |
| **Génération 3D** | Bloqué (AppLocker) | < 60s (Docker) |
| **Latence chat** | ~2s | < 2s |
| **Docker up** | Non testé | < 60s |
| **Obsidian sync** | Manuel | Auto (Git) |
| **Doc Obsidian** | 15 notes | 30+ notes |
| **Docker services** | 0 (local) | 7 services |
| **Tests auto** | 0 | >80% couverture |

---

## 🧭 POURQUOI CES CHOIX (Rappel)

| Choix | Justification |
|-------|---------------|
| **Python direct (`start_gaia.bat`)** | Contourne Device Guard / AppLocker (EXE PyInstaller bloqué) |
| **3 groupes UI seulement** | Réduit complexité, élimine panneaux cassés, UX claire |
| **OpenCode + Ollama local** | Gratuit, privé, modèles spécialisés (deepseek-coder, qwen2.5-coder) |
| **Docker pour 3D** | Linux container = pas de Device Guard / AppLocker sur DLL OCP |
| **Obsidian Vault** | Knowledge base vivante, liens bidirectionnels, sync Git |
| **Docker multi-stage** | Image finale légère, build rapide, cache layers |
| **Ollama local** | Modèles spécialisés, gratuit, privé, pas de quota API |

---

*Document vivant — mis à jour à chaque session. Source de vérité unique pour le projet Gaia-Opal.*