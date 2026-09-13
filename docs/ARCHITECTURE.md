# Architecture — Gaia-OS / Gaia-Opal

**Version :** `v1.2.0-opal` · **Dernière MAJ :** 2026-09-10  
**Référence :** [`ETAT-PROJET.md`](../ETAT-PROJET.md) · [`ENTRYPOINTS.md`](ENTRYPOINTS.md) · [`REPRISE-ZERO.md`](REPRISE-ZERO.md)

---

## 1. Vue d'ensemble

Gaia est organisé en **quatre couches** : noyau OS, logique métier, applications UI, et shell graphique.

```
┌──────────────────────────────────────────────────────────────────────────┐
│  COUCHE PRÉSENTATION — Gaia-Opal (PyQt6)                                 │
│  gaia_opal.py · ui/ · gaia_chat.py                                       │
│  Mode simple (GaiaMinimalShell) │ Mode expert (34 modules + inspecteur)  │
├──────────────────────────────────────────────────────────────────────────┤
│  COUCHE APPLICATIONS — apps/                                             │
│  registry.py (34 AppSpec) · */panel.py (BaseAppPanel) · call_tool()      │
├──────────────────────────────────────────────────────────────────────────┤
│  COUCHE MÉTIER — core/ + modules/                                        │
│  config · savoir · agents · réseau · mail · vision · backup · RAG…       │
├──────────────────────────────────────────────────────────────────────────┤
│  COUCHE NOYAU — kernel/                                                  │
│  boot_os() · ToolRegistry (~151 outils) · services · cluster · audit     │
└──────────────────────────────────────────────────────────────────────────┘
                              ▲
                    GAIA_BASE (config, state, memory, logs)
```

| Propriété | Valeur |
|-----------|--------|
| Apps enregistrées | **34** (`apps/registry.py`) |
| Agents spécialisés | **9** (`core/specialist_agents.py`) |
| Outils ToolRegistry | **~151** (scan `modules/` + manifest) |
| Modes UI | **Simple** (novice) · **Expert** |
| Réseau | SIM auto · matériel Windows · Trust=0 |
| Langue | Interface et réponses **100 % français** |

---

## 2. Chaîne de démarrage

```mermaid
sequenceDiagram
    participant BAT as Lancer-GaiaOpal.bat
    participant RUN as gaia_opal_run.py
    participant OS as os.py native
    participant K as kernel/boot_os
    participant UI as gaia_opal.py

    BAT->>RUN: venv + crash_guard + logs
    RUN->>OS: subprocess
    OS->>K: INIT → MOUNT → START → READY
    OS->>UI: GaiaOpalWindow
    UI->>K: _boot_kernel() idempotent
```

| Étape | Fichier | Rôle |
|-------|---------|------|
| 1 | `Lancer-GaiaOpal*.bat` | Résout `GAIA_BASE`, lance le Python du venv |
| 2 | `gaia_opal_run.py` | Anti-crash, HiDPI, re-exec venv, journal `logs/` |
| 3 | `os.py native` | Boot kernel Gaia-OS, bannière `Gaia-OS Ready` |
| 4 | `gaia_opal.py` | `QApplication` + `GaiaOpalWindow` |
| 5 | `bootstrap.py` | **Premier import** — `sys.path` : repo, `core/`, `modules/` (jamais `kernel/` seul) |

**Règle d'import :** `import bootstrap` avant tout import Gaia. Ne pas polluer `PYTHONPATH` (conflit cv2/numpy avec venv Hermes).

Détail : [`ENTRYPOINTS.md`](ENTRYPOINTS.md)

---

## 3. Fenêtre principale — `GaiaOpalWindow`

Fichier : `gaia_opal.py` · classe `GaiaOpalWindow(QMainWindow)`

### Structure physique

```
┌─────────────────────────────────────────────────────────────────────────┐
│ [Bannière kernel — dégradé / erreur boot]                               │
├──────────────┬──────────────────────────────────────┬───────────────────┤
│ ExpertSidebar│           CenterStage                │ InsightRail       │
│   284 px     │     QStackedWidget (34 panneaux)     │     300 px        │
│              │     fil d'Ariane · chrome module     │  ┌─────────────┐ │
│ · 5 groupes  │                                      │  │ État        │ │
│ · filtre     │                                      │  │ Créations   │ │
│ · thèmes     │                                      │  └─────────────┘ │
│ · mode       │                                      │  status_column  │
└──────────────┴──────────────────────────────────────┴───────────────────┘
```

| Composant | Fichier | Rôle |
|-----------|---------|------|
| `ExpertSidebar` | `ui/expert_sidebar.py` | Navigation 5 groupes, filtre, thèmes, bascule mode |
| `CenterStage` | `ui/center_stage.py` | Zone centrale, fil d'Ariane compact, stack de panneaux |
| `InsightRail` | `ui/insight_rail.py` | Colonne droite (État / Créations) — remplace l'ancien `InspectorColumn` |
| `StatusColumn` | `ui/status_column.py` | CPU/RAM, cluster RJ45, Wi‑Fi/BT, USB, mail non-lus |
| `LiveCreations` | `ui/live_creations.py` | Feed images 3D / créations temps réel |

**Alias de compatibilité** (tests et panneaux legacy) :
- `win.status_column` → `inspector.status_column`
- `win.live_creations` → `inspector.live_creations`
- `win.preview` → `status_column`

### Layout dynamique (V33)

- Ordre des panneaux persisté dans `state/layout.json`
- `register_app()` / `unregister_app()` — apps à chaud
- `set_panel_order()` appliqué au boot via `_load_layout_state()`

---

## 4. Deux modes UI

Géré par `core/ui_mode.py` : `MODE_NOVICE` | `MODE_EXPERT`

### 4.1 Mode simple (novice)

```
Accueil = app "cube" → ui_cube.CubeHome → ui/gaia_minimal.GaiaMinimalShell
```

```
┌────────────────────────────────────────────────────────────────┐
│ Header: Ga-ia · [Agent ▼] · 📷 · 🧠 · Auto · Expert            │
├────────────────────────────────────────────────────────────────┤
│ Corps: chat scroll (bulles) + suggestions + composer             │
│ Tiroir bas: MediaBar (📷, masqué par défaut)                   │
│ Tiroir droit: Knowledge (apps/knowledge/panel.py) 🧠 (optionnel) │
└────────────────────────────────────────────────────────────────┘
```

| Fichier | Rôle |
|---------|------|
| `ui/gaia_minimal.py` | Shell conversation v2 |
| `apps/knowledge/panel.py` | Ajout / index / recherche savoir (remplace `ui/knowledge_drawer.py`) |
| `ui/media_bar.py` | Caméra + micro |
| `ui/minimal_qss.py` | Styles QSS mode minimal |
| `gaia_chat.GaiaAgent` | Moteur chat (partagé expert) |

En mode novice : sidebar et inspecteur masqués (`inspector.setMaximumWidth(0)`).

### 4.2 Mode expert

- Sidebar visible (284 px), inspecteur visible (300 px)
- Panneau courant dans `CenterStage.stack`
- 34 modules groupés via `EXPERT_NAV_GROUPS` dans `apps/registry.py`
- Vue panneau simplifiée si `GAIA_SIMPLE_UI=1` (défaut) — `apps/base.py`

---

## 5. Couche applications (`apps/`)

### Registre

`apps/registry.py` — **34 `AppSpec`** :

```python
AppSpec(app_id, title, description, icon, factory_path, class_name, tools=[])
```

| Groupe expert | Apps |
|---------------|------|
| 💬 Parler & Créer | chat, dreams, studio3d, voice, imagegen |
| 📅 Quotidien | agenda, mail, files, knowledge, network |
| 🏠 Environnement | home, sense, world, vision |
| 🚀 Agent & Ops | autopilot, skills, fleet, deploy |
| 🔧 Technique | terminal, codegraph, health, github, unreal |

### Panneaux

- Chaque app : `apps/<id>/panel.py` hérite de `BaseAppPanel` (`apps/base.py`)
- Accès outils : `call_tool(name, **kwargs)` → `kernel.tool.get_tool_registry()`
- Ergonomie : `core/module_ergonomics.py` (tier, complexité, actions simples)
- Validation : `core/module_validation.py` + manifest `config/gaia_apps_manifest.json`

### Apps spéciales (hors dossier `apps/`)

| ID | Module | Classe | Rôle |
|----|--------|--------|------|
| `cube` | `ui_cube.py` | `CubeHome` | Accueil mode simple |
| `chat` | `gaia_chat.py` | `GaiaChatPanel` | Chat expert (panneau dédié) |

Liste complète : [`APPS.md`](APPS.md)

---

## 6. Pipeline conversation (chat)

```
Utilisateur
    │
    ▼
GaiaMinimalShell._send()  ou  GaiaChatPanel
    │
    ▼
GaiaAgent.process()          ← gaia_chat.py
    │
    ├─► detect_agent()       ← core/specialist_agents.py (7 agents)
    ├─► match_nl_intent()    ← core/nl_intents.py (21+ intentions)
    ├─► context_for_llm()    ← core/knowledge.py (RAG injecté)
    │
    ├─► Ollama local         ← http://127.0.0.1:11434 (optionnel)
    │       └── function-calling <<TOOL:{"name":...}>>
    │
    └─► ToolRegistry.execute() ← kernel/tool.py
            └── modules/* (wifi_scan, mail draft, health, …)
```

| Agent | Domaine | Apps liées |
|-------|---------|------------|
| ✨ auto | Routage automatique | Toutes (détection) |
| 🧠 Savoir | Mémoire, RAG | files, knowledge |
| 🎨 Création | Chat, images, 3D, voix | chat, imagegen, studio3d, dreams, voice |
| 📅 Quotidien | Agenda, mail, maison | agenda, mail, home |
| 👁 Vision | Caméras, présence, monde | vision, sense, world |
| ⚙ Système | Réseau, santé | network, health |
| 🚀 Ops | Autopilot, deploy, dev | autopilot, deploy, github, fleet, codegraph, terminal, skills, unreal |

Détail : [`EQUIPE-AGENTS.md`](EQUIPE-AGENTS.md) · [`AGENTS-SPECIALISES.md`](AGENTS-SPECIALISES.md)

---

## 7. Centre d'intelligence (savoir)

Fichier central : `core/knowledge.py`

| Source | Module | Rôle |
|--------|--------|------|
| Faits légers | `core/memory_store` | remember / recall |
| Vault RAG | `core/memory_store` | chunks vectoriels personnels |
| Docs projet | `modules/rag_docs` | index PDF/MD sous `GAIA_BASE/docs` |
| Ingest fichiers | `knowledge_ingest/` | fichiers importés horodatés |

Surfaces UI :
- **Mode simple** : `apps/knowledge/panel.py` (tiroir 🧠)
- **Mode expert** : `apps/knowledge/panel.py`

Détail : [`KNOWLEDGE.md`](KNOWLEDGE.md)

---

## 8. Noyau Gaia-OS (`kernel/`)

### Boot — `kernel/boot.py`

| Phase | Action |
|-------|--------|
| **INIT** | Déclaration des services, dépendances |
| **MOUNT** | Ressources fichiers, IPC, locks |
| **START** | Threads, listeners |
| **READY** | ToolRegistry peuplé, système opérationnel |

Commandes : `python os.py audit` (sans boot) · `python os.py status`

### ToolRegistry — `kernel/tool.py`

- Scan automatique de `modules/` et `config/gaia_apps_manifest.json`
- Chaque outil : nom, description, callable, catégorie, source
- Exécution : `registry.call(name, **kwargs)`
- Trust=0 : outils sensibles retournent `trust_blocked` sans confirmation

### Services notables

| Module | Rôle |
|--------|------|
| `kernel/node.py` | Cluster RJ45, ping nœuds |
| `kernel/audit.py` | Gaialyzer — audit statique |
| `kernel/supervisor_agent.py` | Orchestration multi-tâches |
| `kernel/transport.py` | IPC inter-processus |
| `modules/agent_loop.py` | Boucle O-R-A-V Autopilot |

---

## 9. Couche métier (`core/` + `modules/`)

### `core/` — transversal

| Domaine | Fichiers clés |
|---------|---------------|
| Config | `gaia_common.py`, `gaia.json` via `cfg()` |
| UI mode | `ui_mode.py` |
| Trust | `confirm_tokens.py`, `autopilot.py` |
| NL | `nl_intents.py`, `specialist_agents.py` |
| Ergonomie | `module_ergonomics.py`, `module_validation.py` |
| Secrets | `secrets.py` |
| Compagnon | `companion_vibes.py` (11 ambiances — code présent, hors UI v2) |

### `modules/` — moteurs (~89 fichiers)

Exemples : `voice_engine`, `vision_engine`, `oauth_graph`, `email_client`, `network_devices`, `backup_encryption`, `rag_docs`, `creations_bus`, `crawl4ai_store`…

Découverte : auto-registrés comme outils ToolRegistry au boot.

---

## 10. Réseau et cluster

### Modes réseau

| Mode | Condition |
|------|-----------|
| **SIM** | Linux, VM, pas de `netsh`, ou toggle UI |
| **Windows réel** | `netsh` Wi‑Fi + PowerShell Bluetooth |
| **Forcer** | Confirmation Trust=0 + `network_force_recovery.py` |

Persistance : `state/network_backend_pref.json`, `state/network_sim.json`  
Backend : `GAIA_NET_BACKEND=sim|real` (env)

### Cluster RJ45

| Nœud | IP défaut | Rôle |
|------|-----------|------|
| Puissance | `10.0.0.1` | LLM lourds, orchestration |
| Mini-PC | `10.0.0.2` | Always-on, caméra |

Config : `config/gaia.json` → `node_pc_ip`, `node_minipc_ip`  
Ping : `kernel/node.portable_ping` · affichage `StatusColumn`

---

## 11. Courriel (v1.1.1)

| Couche | Fichier | État |
|--------|---------|------|
| Brouillons locaux | `modules/email_client.py` | Toujours disponible |
| OAuth Microsoft | `modules/oauth_graph.py` | Graph API (sendMail, boîte, reply, forward) |
| UI | `apps/mail/panel.py` | Onglets brouillon + boîte + OAuth |
| Trust | `confirm_tokens.py` | Envoi confirmé obligatoire |

Activation OAuth : `GAIA_OAUTH_UI=1` ou `oauth_ui_enabled: true` dans config.

---

## 12. Autopilot

```
core/autopilot.py          ← file d'objectifs, policy Trust
modules/agent_loop.py      ← exécution O-R-A-V
GaiaAgent / Terminal       ← commandes autopilot on|off
```

- **Seul** chemin Autopilot peut bypasser Trust=0 (policy autonome explicite)
- Kill-switch : `GAIA_AUTOPILOT=0`
- Audit : `data/autopilot/audit.jsonl`

---

## 13. Persistance locale (`GAIA_BASE`)

| Chemin | Contenu |
|--------|---------|
| `config/gaia.json` | Config principale (IPs, OAuth, flags) |
| `config/gaia_apps_manifest.json` | Manifest unifié 34 apps + outils |
| `state/layout.json` | Ordre panneaux expert (V33) |
| `state/nodes.json` | État cluster |
| `memory/memory.json` | Faits mémorisés |
| `knowledge_ingest/` | Fichiers ingest savoir |
| `logs/` | `gaia.log`, `boot.log`, crashes |
| `data/autopilot/` | Queue goals, audit |

Tout est **local** — filesystem éphemère sur Render ; en production desktop = dossier utilisateur / `C:\Gaia`.

---

## 14. Thèmes et styles

| Fichier | Rôle |
|---------|------|
| `ui/themes.py` | Palettes (défaut **Orange Rouille** / Wasteland) |
| `ui/minimal_qss.py` | QSS shell minimal v2 |
| `ui/card_styles.py` | Cartes verre, tokens couleur |
| `ui/theme.py` | Zoom police, accessibilité AA |

Thèmes commutables à chaud via sidebar expert.

---

## 15. Qualité et validation

| Gate | Commande | Seuil |
|------|----------|-------|
| **A — SIM/CI** ✅ | `phase_correction_runner --all` | 0 échec |
| | `bench_features.py` | 26/26 PASS |
| | `pytest tests/ --ignore=tests/gui` | 165 passed |
| **B — Windows** ⏳ | `Lancer-Checklist-V1.2.0.bat` | UI + réseau + Graph réel |

Rapports : `PHASE-CORRECTION-latest.md` · `BENCHMARK-BOUCLE-latest.md` · `TEST_LOG.md`

---

## 16. Build et déploiement

| Artefact | Outil |
|----------|-------|
| `Gaia-Opal-1.2.0-opal.exe` | PyInstaller `build_opal.spec` |
| `Gaia-Opal-Setup-1.2.0-opal.exe` | Inno Setup `installer/gaia_opal.iss` |
| Installateur complet | `Install-Gaia.bat` |

Voir [`BUILD-AND-INSTALL.md`](BUILD-AND-INSTALL.md) · [`installer/README-INSTALLATION.md`](../installer/README-INSTALLATION.md)

---

## 17. Pentest Hub

### Architecture

```
apps/pentest_hub/panel.py — PentestHubPanel (BaseAppPanel)
├── 8 onglets (Scan, Exploit, Bruteforce, Web, Réseau, Post-Exploit, Batch, Rapport, OSINT)
├── ~50 boutons avec descriptions
├── Presets (rapide, complet, furtif, agressif)
├── Parsing Nmap/Hydra/Metasploit
└── Export rapports (JSON, HTML, Markdown)
```

### Sécurité

| Risque | Sévérité | Mitigation |
|--------|----------|------------|
| `shell=True` avec entrées utilisateur | HIGH | Utiliser `shell=False` + liste args, ou `shlex.quote()` |
| target non validé (IP/domaine) | MEDIUM | Valider avec `ipaddress` module |
| user non validé (alphanumérique) | MEDIUM | Restreindre à `[a-zA-Z0-9_]+` |

**Trust=0:** Toutes les commandes sont loguées (`_log_action`) et affichées avant exécution.

---

## 18. Module RAG (Retrieval Augmented Generation)

### Architecture

```
apps/rag/panel.py — RagPanel (BaseAppPanel)
├── Onglet Importer (dossier/fichier)
├── Onglet Rechercher (similarité sémantique)
└── Onglet Chat (conversation avec documents)

modules/rag_docs.py — Moteur RAG
├── index_docs() — Indexation de dossier
├── ingest_capture() — Indexation de fichier
├── docs_query() — Recherche sémantique
└── index_info() — Statistiques de l'index
```

### Pipeline

```
Document (PDF/DOCX/TXT/MD)
    │
    ▼
rag_docs.index_docs() → découpage en chunks
    │
    ▼
Embeddings locaux (Ollama nomic-embed-text)
    │
    ▼
Stockage vectoriel (GAIA_BASE/memory/)
    │
    ▼
docs_query(question) → similarité cosinus → top_k résultats
```

### Caractéristiques

- **100% offline** — aucun appel cloud
- **Formats supportés** : PDF, DOCX, TXT, MD, CSV, JSON, LOG
- **Embeddings locaux** via Ollama (nomic-embed-text)
- **Stockage** : `GAIA_BASE/memory/rag_index/`

---

## 19. Bridge Rust FFI

### Architecture

```
modules/gaia_ffi.py — Bridge ctypes → Rust DLL
├── Chargement DLL (Windows .dll, Linux .so, macOS .dylib)
├── Types FFI (wifi_*, bt_*, usb_scan, network_telemetry/snapshot/diagnostic)
├── create / system / knowledge (cdylib séparées)
├── Parsing JSON des réponses
└── Fallback Python si DLL absente

modules/gaia_rust_bridge.py — Wrapper Pythonique
├── wifi_scan() / wifi_status() / bt_* / usb_scan()
├── network_telemetry() / network_snapshot() / network_diagnostic()
├── create_status / dream_seed / system_telemetry / knowledge_search
└── is_rust_available() → bool
```

### Intégration Network Panel

```
apps/network/panel.py — NetworkPanel
├── _network_module() → gaia_rust_bridge (fallback: network_devices)
├── _bt_module() → gaia_rust_bridge (fallback: bluetooth_devices)
├── _usb_tab() → usb_scan via bridge
└── _rust_available: bool (disponibilité DLL)
```

### Contrat API

```python
# Succès
{"ok": True, "result": {...}, "backend": "rust"}

# Échec
{"ok": False, "error": "description", "code": "error_code"}

# Fallback Python (si DLL absente)
{"ok": True, "result": {...}, "backend": "sim"}
```

### DLL disponibles

| Plateforme | Fichier | Taille |
|------------|---------|--------|
| Windows | `modules/gaia_network.dll` | ~3.5 MB |
| Linux | `modules/libgaia_network.so` | ~3.1 MB |

---

## 20. Legacy et hors périmètre

| Élément | Statut |
|---------|--------|
| `ui/novice_home.py` | Legacy — remplacé par `GaiaMinimalShell` |
| `ui/main_window.py` | Déprécié — ancien shell 6 panneaux |
| `gaia_app.py` | Déprécié v1.1 |
| `supervisor.py` | Web FastAPI — opt-in `GAIA_ALLOW_WEB=1` |
| `legacy/archived/` | Archives UI anciennes |

---

## 19. Liens

| Document | Sujet |
|----------|-------|
| [**architecture-visuelle.html**](architecture-visuelle.html) | **Schéma visuel** — couches, layouts, captures |
| [`FEUILLE-DE-ROUTE-DEVELOPPEMENT.md`](FEUILLE-DE-ROUTE-DEVELOPPEMENT.md) | Roadmap V1–V100 |
| [`HISTORIQUE-V100.md`](HISTORIQUE-V100.md) | Matrice volumes |
| [`TRUST-AND-SECURITY.md`](TRUST-AND-SECURITY.md) | Trust=0, jetons |
| [`CONFIG.md`](CONFIG.md) | Variables d'environnement |
| [`RELEASE-V1.2.0-OPAL.md`](RELEASE-V1.2.0-OPAL.md) | Notes de release |
