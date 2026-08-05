# 🗺️ FEUILLE DE ROUTE GAIA-OPAL — RÉSUMÉ EXÉCUTIF

> **⚠️ DOCUMENT HISTORIQUE (août 2026)** — décrit la phase v0.12 → v1.0 (web-first, `start_gaia.bat`, `ui/main_window`).  
> **État actuel v1.0.0-opal :** [`ETAT-PROJET.md`](ETAT-PROJET.md) · [`docs/README.md`](docs/README.md) · lanceur **`Lancer-GaiaOpal.bat`** · **21 apps** · **pas de web par défaut**.

**Dernière MAJ historique :** 2026-08-02 | **Version visée à l'époque :** v0.12 → v1.0

---

## État v1.0.0-opal (résumé actuel)

| Élément | Réalité 2026-08-04 |
|---------|-------------------|
| Entry point | `gaia_opal.py` / `Gaia-Opal.exe` |
| Lanceur | `Lancer-GaiaOpal.bat` → `os.py native` |
| Apps | 21 (`apps/registry.py`) |
| UI | 3 colonnes + `status_column` |
| Web :8001 | Désactivé sauf `GAIA_ALLOW_WEB=1` |
| Tests GUI | `Lancer-Tests-GUI.bat` |

---

## Contenu historique ci-dessous (v0.12)

## 🎯 CE QU'ON A FAIT (Résumé)

| # | Action | Pourquoi | Résultat |
|---|--------|----------|----------|
| **1** | Simplification radicale UI | Trop de panneaux cassés, UX confuse | 3 groupes seulement : CRÉATION / PERCEPTION / OUTILS |
| **2** | Nettoyage code mort | Imports inutilisés, placeholders, doublons | Code allégé, compile clean |
| **3** | Fix bugs critiques | Crashs au lancement, UI cassée | B1, B2, B6 corrigés |
| **4** | Device Guard contourné | EXE PyInstaller bloqué par Windows | `start_gaia.bat` (Python direct) |
| **5** | Génération Image fonctionnelle | SD-Turbo local | 7.3s / image, PNG généré |
| **6** | OpenCode intégré | Automatiser fixes bugs | Profil `coder` + `opencode.json` |
| **6** | Obsidian Vault créé | Knowledge base centralisée | Structure complète + bugs documentés |
| **7** | Docker Architecture | Déploiement prod + 3D unblocked | docker-compose + Dockerfile multi-stage |
| **8** | `start_gaia.bat` | Contourner Device Guard | Lance serveur + UI en Python direct |

---

## 🔴 CE QUI NE MARCHE PAS ENCORE

| Problème | Cause | Solution |
|----------|-------|----------|
| **EXE PyInstaller bloqué** | Device Guard / AppLocker bloque DLL OCP (CadQuery) | Contourné : `start_gaia.bat` (Python direct) |
| **Génération 3D bloquée** | DLL OCP (OpenCASCADE) non signées → AppLocker | Docker requis (Linux container = pas de Device Guard) |
| **Caméra auto-start bug** | `cam_idx` = None → TypeError | Fix en cours (OpenCode) |
| **OpenCode config** | Config OpenCode rejetée (schema) | Config minimaliste fonctionnelle |

---

## 📦 ARCHITECTURE FINALE (v1.0 visée)

```
Gaia-Opal/
├── start_gaia.bat          ← LANCEUR UNIQUE (Python direct)
├── gaia_opal.py            ← Entry point
├── gaia_opal.py            ← Entry point
├── ui/
│   ├── main_window.py      ← 3 groupes : CRÉATION / PERCEPTION / OUTILS
│   ├── activity_bar.py     ← Sidebar élargie (80px), labels complets
│   ├── panels/
│   │   ├── creator3d.py    ← Générateur 3D (daemon CadQuery)
│   │   ├── image_gen.py    ← Générateur Image (SD-Turbo)
│   │   ├── camera.py       ← Flux MJPEG + auto-start
│   │   ├── dashboard.py    ← CRT + VU + ressources
│   │   ├── files.py        ← Raccourcis Vault/Models/Memory
│   │   └── chat.py         ← Chat Gaïa (routing + RAG)
│   ├── widgets/
│   │   ├── viewer3d.py     ← STL Viewer 2.5D (cuir)
│   │   └── crt.py          ← CRTWidget + MonitorStack
│   └── themes.py           ← 7 thèmes, 31 clés, 0 hardcode
├── modules/
│   ├── gaia_3d.py          ← Daemon CadQuery (daemon chaud)
│   ├── image_gen.py        ← SD-Turbo (diffusers)
│   ├── gaia_dreams_image.py ← Dreams (style onirique)
│   ├── network.py          ← Scan LAN, ping, Ollama health
│   ├── files.py            ← Backend fichiers (gaia_common.cfg)
│   └── agenda.py           ← Façade unifiée (daily_agent + smart_agenda)
├── kernel/                 ← Core services (tool, eventbus, scheduler)
├── core/
│   ├── gaia_common.py      ← Config unique (cfg), ok/err, logging
│   └── error_log.py        ← Registre erreurs runtime
├── opencode.json           ← Config OpenCode (modèle, outils, règles)
├── start_gaia.bat          ← LANCEUR UNIQUE (Python direct)
├── docker-compose.yml      ← Stack complète (Traefik, Ollama, Redis, MinIO, Grafana)
├── Dockerfile              ← Multi-stage (base → builder → runtime)
├── FEUILLE-DE-ROUTE.md     ← Cette feuille de route
└── FEUILLE-DE-ROUTE.md     ← Vault Obsidian (D:/Gaia/Obsidian-Vault)
```

---

## 🎯 PROCHAINES ÉTAPES (Ordre de priorité)

### 🔴 URGENT (Cette semaine)
| # | Action | Outil | Temps | Bloquant |
|---|--------|-------|-------|----------|
| 1 | Fix B1: `cam_idx NoneType` | OpenCode | 30 min | Caméra crash |
| 2 | Fix B2: Caméra auto-start | OpenCode | 30 min | Pas de flux auto |
| 3 | Configurer Ollama local pour OpenCode | Terminal | 15 min | OpenCode inopérant |

### 🟠 IMPORTANT (Semaine 1)
| # | Action | Outil | Temps |
|---|--------|-------|-------|
| 4 | Test OpenCode sur B1 | OpenCode | 30 min |
| 5 | Fix B2 complet (auto-start + flux MJPEG) | OpenCode | 1h |
| 6 | Configurer Ollama modèles (pull) | Terminal | 15 min |
| 6 | Créer vault Obsidian Gaia (sync) | Obsidian | 30 min |

### 🟡 IMPORTANT (Semaine 2)
| # | Action | Outil | Temps |
|---|--------|-------|-------|
| 7 | Pipeline OpenCode complet (finder→analyst→coder→reviewer) | OpenCode | 2h |
| 8 | Tests auto (pre-commit + CI) | GitHub Actions | 2h |
| 9 | docker-compose.yml complet + test | Docker | 2h |
| 10 | Dockerfile multi-stage + build | Docker | 1h |

### 🟢 NICE TO HAVE (Semaine 3-4)
| # | Action | Outil | Temps |
|---|--------|-------|-------|
| 11 | Alternative 3D sans CadQuery (trimesh) | Python | 2h |
| 12 | Docker 3D service (gaia-3d container) | Docker | 2h |
| 13 | Monitoring Grafana + alertes | Docker | 1h |
| 14 | Doc utilisateur + installateur | MkDocs/Inno | 4h |

---

## 🎯 OBJECTIFS v1.0 (2026-08-20)

| Métrique | Cible | Mesure |
|----------|-------|--------|
| **Stabilité** | 0 crash / 24h | Registre erreurs vide |
| **Génération image** | < 10s | Logs temps |
| **Génération 3D** | < 60s (si Docker) | Logs temps |
| **Latence chat** | < 2s | Latence Ollama |
| **Docker up** | < 60s | `docker compose up` |
| **Obsidian sync** | Auto | Git status clean |
| **Doc complète** | 100% | Couverture modules |

---

## 🧭 POURQUOI CES CHOIX ?

| Choix | Justification |
|-------|---------------|
| **Python direct (`start_gaia.bat`)** | Contourne Device Guard / AppLocker qui bloque l'EXE PyInstaller (DLL OCP non signées) |
| **3 groupes UI seulement** | Réduit complexité, élimine panneaux cassés, UX claire |
| **OpenCode + Ollama local** | Gratuit, privé, pas de quota API, modèles spécialisés (deepseek-coder, qwen2.5-coder) |
| **Docker pour 3D** | Linux container = pas de Device Guard / AppLocker sur DLL OCP |
| **Obsidian Vault** | Knowledge base vivante, liens bidirectionnels, sync Git |
| **Docker multi-stage** | Image finale légère (~40MB), build rapide, cache layers |
| **Ollama local** | Modèles spécialisés (deepseek-coder, qwen2.5-coder, nemotron3-ultra), gratuit, privé |

---

## 📊 MÉTRIQUES ACTUELLES

| Métrique | Valeur | Cible v1.0 |
|----------|--------|------------|
| **Lignes de code** | ~15k | ~12k (nettoyage) |
| **Modules Python** | 18 | 12 (nettoyage) |
| **Panels UI** | 6 | 6 |
| **Thèmes** | 7 | 7 |
| **Bugs critiques ouverts** | 2 (B1, B2) | 0 |
| **Bugs contournés** | 2 (B3, B4) | Documentés |
| **Tests auto** | 0 | >80% couverture |
| **Doc Obsidian** | 15 notes | 30+ notes |
| **Docker services** | 0 (local) | 7 services |

---

*Document vivant — mis à jour à chaque session. Source de vérité unique pour le projet Gaia-Opal.*