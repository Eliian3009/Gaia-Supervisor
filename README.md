# ▌GAIA-OS / Gaia-Opal — v10.0.0-opal-gaiafinal

[![License: MIT](https://img.shields.io/badge/License-MIT-amber.svg)](LICENSE)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](requirements.txt)
[![English README](https://img.shields.io/badge/README-English-blue.svg)](README.en.md)

**Gaia-OS** est le noyau local (kernel, services, ToolRegistry). **Gaia-Opal** est l'interface bureau native — compagnon IA **offline**, **Trust=0**, **100 % français**, **sans page web** par défaut.

> **Version :** `v10.0.0-opal-gaiafinal` (GAIA-OS complète : Mesh + mobile + autonomie + sécurité + produits finaux)  
> **EXE :** `Gaia-Opal-<version>.exe` · **Entry UI :** `gaia_opal.py`  
> **Dépôt :** [github.com/Eliian3009/Gaia-Supervisor](https://github.com/Eliian3009/Gaia-Supervisor)  
> **Doc :** [`docs/README.md`](docs/README.md) · **Contribuer :** [`CONTRIBUTING.md`](CONTRIBUTING.md) · **Sécurité :** [`SECURITY.md`](SECURITY.md)

---

## 🌐 Installation publique

```bash
git clone https://github.com/Eliian3009/Gaia-Supervisor.git
cd Gaia-Supervisor
```

| Profil | Commande |
|--------|----------|
| **Utilisateur Windows** | `Install-Gaia.bat` puis `Lancer-GaiaOpal-Avec-Ollama.bat` |
| **Développeur** | `pip install -r requirements.txt` · copier `config/gaia.json.example` → `config/gaia.json` |
| **Modèle LLM** | `ollama pull qwen3:14b` (défaut chat) |

Licence **MIT** · [README anglais](README.en.md) · [Contribuer](CONTRIBUTING.md) · [Sécurité](SECURITY.md) · [Releases](https://github.com/Eliian3009/Gaia-Supervisor/releases)

---

| Principe | Détail |
|----------|--------|
| **Offline-first** | Modèles et données sous `GAIA_BASE` — aucun cloud obligatoire |
| **Trust=0** | Aucune action réseau/mail/deploy sans confirmation humaine ou Autopilot explicite |
| **Deux modes** | **Simple** (chat Ga-ia + 5 agents) · **Expert** (32 modules groupés) |
| **Ergonomie** | Actions en 1–2 clics · résultat en français · JSON repliable (`GAIA_SIMPLE_UI=1`) |
| **Thème UI** | **Orange Rouille** par défaut — texture cuivre homogène, cartes verre |
| **Compagnon vivant** | 11 ambiances — suggestions adaptées au style d'usage |
| **Langage courant** | Chat NL → outils via `core/nl_intents.py` (30 modules) |
| **Robustesse** | Mode SIM auto si matériel absent |
| **Langue** | Interface 100 % française |

---

## 🚀 Nouveautés v10.0.0-opal-gaiafinal (V201→V237)

### 🌐 Mesh réseau local (RJ45 direct 10.0.0.x)
| Module | Vol | Fonction |
|--------|-----|----------|
| `core/network_sweep.py` | V224 | Scan réseau avancé : découverte ARP/ping, ports Mesh (22/80/443/445/3389/11434/6333/5000/8001), services + ports dangereux, refus réseaux publics |
| `modules/wifi_force_recovery.py` | V223 | Forçage réseau automatisé : diagnose, reconnect, reset TCP/IP, flush DNS, set DNS, bridge RJ45 (Trust=0) |

### 📱 Mobile & synchronisation (iPhone ↔ Mesh)
| Module | Vol | Fonction |
|--------|-----|----------|
| `modules/sync_agenda.py` | V225 | Sync agenda/contacts Windows (Outlook COM + PowerShell + .contact) |
| `modules/mobile_sync.py` | V227 | Sync mobile iPhone (présence + documents delta + agenda) |
| `modules/notifications.py` | V226 | Notifications push (ntfy optionnel + WebSocket locale + audit) |
| `modules/oauth_qr.py` | V228 | OAuth QR (device-code flow, Trust=0, QR PNG local, token chiffré) |
| `modules/backup_mobile.py` | V229 | Backup mobile chiffré AES-256-GCM at-rest (V196) |

### 🧠 IA & Autonomie
| Module | Vol | Fonction |
|--------|-----|----------|
| `modules/multi_llm_orchestrator.py` | V201 | Orchestration multi-modèles (GPU/CPU/cloud par intent, fallback cascade) |
| `modules/autonomy_suite.py` | V236 | Loop Engineering v2, planificateur prédictif, compagnon comportemental, feedback LoRA, agent spécialisé offline |
| `modules/vision_3d.py` | V230 | Interface 3D webcam (capture Frigate/USB, détection objets, projection points 3D) |
| `modules/voice_assistant.py` | V231 | Assistant vocal offline v2 (STT whisper + TTS edge-tts, 100% local) |

### 🔐 Sécurité & Paramètres
| Module | Vol | Fonction |
|--------|-----|----------|
| `core/security_audit.py` | V235 | Audit sécurité continu (ports dangereux, secrets hardcodés, intégrité backups), score 0-100 |
| `modules/settings_hub.py` | V232 | Paramètres unifiés (comptes/sync/OAuth, réseau Mesh, sécurité 2FA, UI) |
| `core/ui_model_switcher.py` | Fix | Cross-thread PyQt corrigé (V166 : `_guard_slot` + `sip.isdeleted`) |
| `modules/product_suite.py` | V237 | PWA unifiée, API Gateway, docs, build, release v10.0.0-opal-gaiafinal |

---

## 📊 Jalons V201‑V245 — Comptes & Couverture

### Version actuelle : `10.0.0-opal-gaiafinal`

**Total modules** : **45** effectifs dans la plage v201‑v245  
- **32 modules** : tests 5/5 documentés et validés (voir liste ci‑dessous)  
- **13 modules** : tests partiels ou en cours de validation  
- **Taux couverture tests** : 71% tests complets, 29% à valider  

### Répartition par famille fonctionnelle

| Famille | Modules | Tests 5/5 | Overlaps planifiés |
|---------|---------|-----------|-------------------|
| **Sécurité** (v151‑v210) | 12 | 10 | 10 (v201‑v210 ⇄ routing profiles) |
| **Orchestration** (v201‑v230) | 30 | 22 | 10 (sécurité dans profils) + 8 (outils réseau) |
| **Réseau/Mesh** (v223‑v244) | 22 | 17 | 8 (outils réseau dans orchestrator) |
| **Dashboard/Registre** (v240‑v245) | 6 | 6 | 5 (dashboard agrège fonctions précédentes) |

### Couverture globale
- **45/45 modules** couverts par au moins un test
- **32/45 modules** avec tests 5/5 réussis (validés)
- **13/45 modules** tests en cours / à valider
- **Taux de validé** : 71%

### Chevauchements planifiés (24 volumes au total)

1. **v201‑v210 ⇄ v151‑v210** : sécurité intégrée dans routing profiles
   - *Justification* : couches Trust=0 embarquées dans les routing profiles du multi‑llm orchestator
   - *Modules exemples* : v201 (multi_llm_orchestrator), v202‑v210 (profils de routing)

2. **v224‑v230 ⇄ v201‑v230** : outils réseau utilisés par orchestrator
   - *Justification* : network_sweep.py, wifi_force_recovery.py appelés dynamiquement selon l'intent
   - *Modules exemples* : v224 (network_sweep), v225‑v230 (sync_agenda, mobile_sync)

3. **v240‑v244 ⇄ v223‑v244** : dashboard agrège fonctions réseau/sécurité
   - *Justification* : family_report.py et dashboard_families.py synthétisent les fonctionnalités techniques pour l'utilisateur
   - *Modules exemples* : v240 (dashboard_families), v241 (family_report), v242‑v244

4. **v400** : point de transition v301→v400 / v400→v500
   - *Justification* : version de liaison entre les deux eras de Gaia‑Opal (conformité ↔ déploiement)
   - *Module* : v400 (transition/gate)

---

## 🎨 Interface — Orange Rouille

Thème par défaut **Orange Rouille** : grain cuivre brossé, colonnes et cartes en verre (source : `ui/themes.py` → `THEME_DEFAULT`).

### Mode simple (recommandé)

| Capture | Description |
|---------|-------------|
| ![Mode simple](docs/tuto/screenshots/01-fenetre-mode-simple.png) | Accueil — chat Ga-ia + 5 agents |
| ![Conversation](docs/tuto/screenshots/02-mode-simple-conversation.png) | Bulles utilisateur / agent / création |
| ![Autopilot](docs/tuto/screenshots/03-mode-simple-autopilot.png) | Toggle Auto activé |
| ![Tiroir média](docs/validation/screenshots/minimal-ui/03-minimal-tiroir-media.png) | Panneau 📷 caméra / micro |
| ![Conversation outils](docs/validation/screenshots/minimal-ui/04-minimal-conversation.png) | Scan Wi-Fi + savoir en langage courant |

### Mode expert (32 modules)

| Capture | Description |
|---------|-------------|
| ![Mode expert](docs/tuto/screenshots/04-fenetre-mode-expert.png) | Vue expert — chips agents + modules |
| ![Réseau](docs/tuto/screenshots/05-mode-expert-reseau.png) | Module Réseau (Wi-Fi / BT SIM) |
| ![Agenda](docs/tuto/screenshots/06-mode-expert-agenda.png) | Module Agenda — grille calendrier |

| Ressource | Lien |
|-----------|------|
| **Galerie 32 modules** | [`docs/validation/screenshots/index.html`](docs/validation/screenshots/index.html) |
| **Interface minimaliste** | [`docs/validation/screenshots/minimal-ui/index.html`](docs/validation/screenshots/minimal-ui/index.html) |
| **Tokens UI** | [`ui/themes.py`](ui/themes.py) · [`ui/card_styles.py`](ui/card_styles.py) |

```bat
python scripts\capture_tuto_screenshots.py
python scripts\capture_minimal_ui.py
python scripts\capture_all_modules_screenshots.py
python scripts\capture_5_modes_screenshots.py
```

---

## 🧭 5 modes d'interface (intégrés)

Gaia-Opal intègre les **5 concepts** de l'interface unifiée. Sélecteur visible en **mode expert** (barre « Interface » sous les modules) — **boutons ronds animés** avec **icônes SVG** (`assets/icons/skin/`) — choix persisté dans `config/gaia.json` (`ui_skin`).

| # | Mode | Slug | Usage |
|---|------|------|-------|
| 1 | **Chat d'abord** | `chat-first` | Conversation plein écran — zones en pastilles |
| 2 | **Hubs en tuiles** | `hub-tuiles` | 5 portes d'entrée visuelles |
| 3 | **Rail contextuel** | `rail-contextuel` | **Défaut** — rail agents + modules + tiroirs |
| 4 | **Onglets + recherche** | `onglets-recherche` | Onglets + barre modules élargie |
| 5 | **Flux unique** | `flux-unique` | Colonne unique, modules compacts |

| Mode | Capture |
|------|---------|
| Chat d'abord | ![chat-first](docs/validation/screenshots/5-modes/01-chat-first.png) |
| Hubs en tuiles | ![hub-tuiles](docs/validation/screenshots/5-modes/02-hub-tuiles.png) |
| Rail contextuel | ![rail](docs/validation/screenshots/5-modes/03-rail-contextuel.png) |
| Onglets + recherche | ![onglets](docs/validation/screenshots/5-modes/04-onglets-recherche.png) |
| Flux unique | ![flux](docs/validation/screenshots/5-modes/05-flux-unique.png) |

Documentation détaillée : [`docs/presentation/alternatives-unifiees/LIRE.md`](docs/presentation/alternatives-unifiees/LIRE.md)

```python
from core.ui_skin import get_ui_skin, set_ui_skin, list_concepts
set_ui_skin("chat-first")  # persiste dans config/gaia.json
```

---

## ✅ Validation fonctionnelle (2026-08-13)

Batterie exécutée sur VM Linux (`GAIA_SIM=1`, `GAIA_NET_BACKEND=sim`) — commit `main` @ `10.0.0-opal-gaiafinal`.

| Suite | Résultat | Détail |
|-------|----------|--------|
| **pytest** (hors GUI) | **604 passed** / 19 failed / 3 skipped | 6m43s — échecs = Qdrant, CUDA, mesh RJ45, OAuth réel |
| **bench_features** | **26/26 PASS** | 32/32 panneaux · ToolRegistry · Trust=0 |
| **Boot kernel** | **GREEN 8/8** | `python smoke_test.py --boot` |
| **Intégrations** | **11/11** | `test_integrations_smoke.py` |
| **Fonctionnel ciblé** | **11 passed** | Wi-Fi/BT SIM · agenda · connexion · apps smoke |
| **Captures UI** | **45 PNG** | 6 tuto + 5 minimal + 34 modules expert |

### Modules testés avec capture

| Famille | Modules capturés | Test |
|---------|------------------|------|
| 💬 Ga-ia | `cube`, `gaia_hub`, `chat` | ✅ smoke + PNG |
| 📅 Quotidien | `agenda`, `mail`, `files`, `notes`, `contacts` | ✅ calendrier 6 tests |
| 🌐 Connexion | `network`, `connection_hub` | ✅ Wi-Fi/BT SIM 4 tests |
| 🎨 Création | `imagegen`, `dreams`, `studio3d`, `voice` | ✅ panels build |
| 🚀 Ops | `autopilot`, `terminal`, `deploy`, `fleet`, `github` | ✅ bench_features |
| 🏠 Environnement | `home`, `sense`, `world`, `vision` | ✅ panels build |
| ⚙ Paramètres | `settings`, `plugins`, `system` | ✅ panels build |

> Rapport détaillé : [`RAPPORT-ETAT-ACTUEL.md`](RAPPORT-ETAT-ACTUEL.md) · journal : [`TEST_LOG.md`](TEST_LOG.md)

---

## 🧊 Mode simple — recommandé (famille)

```
┌─────────────────────────────────────────────────────────────────────┐
│  Ga-ia · [Agent ▼] · 📷 · 🧠 · Auto · Expert                        │
│  Chat plein écran + suggestions + champ de saisie                   │
│  Tiroirs : 📷 média (bas) · 🧠 savoir (droite)                      │
└─────────────────────────────────────────────────────────────────────┘
```

```bat
Lancer-GaiaOpal-Mode-Simple.bat
```

- **7 agents** : combo en en-tête — [`docs/AGENTS-SPECIALISES.md`](docs/AGENTS-SPECIALISES.md)
- **Tiroirs** 🧠 savoir · 📷 caméra/micro (masqués par défaut)
- **Guide novice** : [`docs/tuto/GUIDE-NOVICE-MINIMAL.md`](docs/tuto/GUIDE-NOVICE-MINIMAL.md) · [HTML](docs/tuto/guide-novice-minimal.html)
- **Autopilot** : toggle « Auto » dans l'en-tête

---

## ⚙ Mode expert — 30 modules · pleine largeur

```
┌─────────────────────────────────────────────────────────────────────┐
│ HEADER : Ga-ia · [Agent ▼] · ⚡ (tiroir état) · 🎨 (tiroirs) · Expert  │
├─────────────────────────────────────────────────────────────────────┤
│ AGENT RAIL : chips agents (auto / chat / créa / …)                    │
│ MODULE CHIP BAR : chips des 30 modules groupés (5 groupes)            │
├─────────────────────────────────────────────────────────────────────┤
│ CENTER STAGE : module courant (lazy-load à l'ouverture)               │
│   + tiroirs latéraux (⚡ état 2 nœuds · 🎨 creations) à droite        │
└─────────────────────────────────────────────────────────────────────┘
```

```bat
Lancer-GaiaOpal-Mode-Expert.bat
```

| Groupe | Modules |
|--------|---------|
| ✨ Ga-ia | Cube, Ga-ia |
| 💬 Parler & Créer | Chat, Rêves, 3D, Voix, Images, Création |
| 📅 Quotidien | Agenda, Courriel, Fichiers, Savoir, Réseau, Plugins, Notes, Contacts |
| 🏠 Environnement | Maison, Sense, World, Vision, Connexion |
| 🚀 Agent & Ops | Autopilot, Skills, Fleet, Deploy, Terminal, Code Graph, Santé, GitHub, Unreal |
| ⚙ Paramètres | Paramètres |

**Comparaison ergonomique** (tier, complexité, actions simples) : [`core/module_ergonomics.py`](core/module_ergonomics.py)

---

## 🚀 Démarrage (Windows)

> **`GAIA_BASE` résolu sans chemin en dur** : `env GAIA_BASE` > `gaia.json["base"]` > **racine du repo** (portable). Aucune dépendance à `D:\Gaia`.

| Utilisateur | Développeur |
|-------------|-------------|
| **`Install-Gaia.bat`** — installateur complet | `pip install -r requirements.txt` |
| `Lancer-GaiaOpal-Mode-Simple.bat` | `set GAIA_BASE=%CD%` puis `python gaia_opal.py` |
| `Lancer-GaiaOpal.bat` (même défaut) | `python os.py native` |
| `Gaia-Opal-Setup-<version>.exe` (MSI) | `installer\Build-Installer.ps1` |
| `Lancer-GaiaOpal-Avec-Ollama.bat` | `Lancer-Tests-GUI.bat` (tests PyQt6) |

**Boot :** `bootstrap` (chemins core/modules) → `gaia_opal_run.py` (crash guard + re-exec venv + boot splash + HiDPI) → `os.py` (`boot_os`) → `kernel` → PyQt6 (`gaia_opal.py`).

> **Test isolé** : dossier `Desktop\Gaia-Opal-Test\Lancer-GaiaOpal-Test.bat` — `GAIA_BASE` forcé sur le dossier de test, logs isolés, ne touche pas l'instance principale.

> Web legacy : `set GAIA_ALLOW_WEB=1` puis `python supervisor.py` — [docs/LEGACY.md](docs/LEGACY.md)

### Prérequis

**Installation automatique :** `Install-Gaia.bat` installe Python 3.11, PyQt6, Ollama, FFmpeg et configure `GAIA_BASE`.

| Composant | Détail |
|-----------|--------|
| Python 3.11 | Mode dev — inclus dans `Gaia-Opal-<version>.exe` (MSI) |
| PyQt6 + deps | `requirements.txt` |
| Ollama | LLM local — `nemotron-nano:9b` |
| FFmpeg 8.1.2 | Caméra / vision (portable) |

> Guide complet : [`installer/README-INSTALLATION.md`](installer/README-INSTALLATION.md)

---

## 📱 32 applications (registre `apps/registry.py`)

Registre : `apps/registry.py` — liste complète : [`docs/APPS.md`](docs/APPS.md) · arborescence : [`ARBORESCENCE-FONCTIONNELLE.md`](ARBORESCENCE-FONCTIONNELLE.md)

cube · gaia_hub · chat · autopilot · skills · codegraph · deploy · sense · world · fleet · files · **knowledge** · terminal · agenda · **network** · **mail** · studio3d · **imagegen** · dreams · health · github · vision · voice · home · **unreal** · connection_hub · notes · contacts · plugins · settings · creation_hub · system

### Niveaux d'usage (ergonomie)

| Tier | Exemples | Usage |
|------|----------|-------|
| 🟢 **Quotidien** | Chat, Agenda, Fichiers, Voix, World | Chat ou 1–2 clics |
| 🎨 **Créer** | Rêves, 3D | Créativité — 2–3 clics |
| 📬 **Communication** | Courriel, Réseau | Confirmation Trust requise |
| 🏠 **Maison** | Domotique, Sense, Vision | Environnement & capteurs |
| 🚀 **Avancé** | Autopilot, Skills, Fleet, Deploy | Autopilot recommandé |
| 🔧 **Technique** | Terminal, Code Graph, Santé, GitHub | IT / développeurs |

### Chat en langage courant

Phrases du type *« scan wifi »*, *« ouvre le courriel »*, *« montre mon agenda »* sont routées vers les outils correspondants :

- Routeur : [`core/nl_intents.py`](core/nl_intents.py)
- Intégration chat : [`gaia_chat.py`](gaia_chat.py)
- Autopilot : [`modules/agent_loop.py`](modules/agent_loop.py)

---

## 📸 Galerie modules (captures réelles)

Générées par `scripts/capture_all_modules_screenshots.py` — **34 PNG** + galerie HTML.

| Module | Capture | Module | Capture |
|--------|---------|--------|---------|
| Chat | ![chat](docs/validation/screenshots/chat.png) | Réseau | ![network](docs/validation/screenshots/network.png) |
| Agenda | ![agenda](docs/validation/screenshots/agenda.png) | Courriel | ![mail](docs/validation/screenshots/mail.png) |
| Images | ![imagegen](docs/validation/screenshots/imagegen.png) | Autopilot | ![autopilot](docs/validation/screenshots/autopilot.png) |
| Terminal | ![terminal](docs/validation/screenshots/terminal.png) | Vision | ![vision](docs/validation/screenshots/vision.png) |

Galerie complète : [`docs/validation/screenshots/index.html`](docs/validation/screenshots/index.html)

### Panneaux historiques (captures/)

| Capture | Description |
|---------|-------------|
| ![Connexion](captures/panneau_connexion.png) | Connection Hub — USB / Wi-Fi / BT / OAuth |
| ![ImageGen](captures/panneau_image_gen.png) | Génération d'images avec fallback subprocess |
| ![Vue globale](captures/vue_globale.png) | Vue d'ensemble 32 apps + kernel |
| ![Cube 3D](captures/cube_outils_3d.png) | Cube 3D — 523 outils / 25 catégories |

---

## 🔒 Trust & sécurité

| Mode | Comportement |
|------|--------------|
| **Trust=0** (défaut) | Chat, Terminal et UI interactifs — pas de mutation silencieuse |
| **confirm_token** | Mail, réseau (forcer) — `QMessageBox` + jeton HMAC |
| **Autopilot ON** | Trust=1 — mutations via `agent_loop` uniquement |

| Module | Fonction |
|--------|----------|
| `core/security_audit.py` (V235) | Audit continu : ports dangereux, secrets hardcodés, intégrité backups |
| `core/trust_guard.py` (V177) | Garde-fou Trust=0, niveau 3 par défaut |
| `core/encryption_at_rest.py` (V196) | Chiffrement AES-256-GCM (backups, tokens OAuth) |
| `core/gaia_secrets.py` | Secrets jamais en clair, source unique `gc.cfg()` |

Détails : [`docs/TRUST-AND-SECURITY.md`](docs/TRUST-AND-SECURITY.md) · [`docs/presentation/trust_by_module.json`](docs/presentation/trust_by_module.json)

---

## 🗺️ Roadmap V1000 → V1900 (build, déploiement, mesh)

> Détail complet + arborescence + vérification 15/15 modules : [`docs/V1000-V1900-CONSOLIDE.md`](docs/V1000-V1900-CONSOLIDE.md)

| Version | Feature | Module | Verify |
|---------|---------|--------|--------|
| V1000 | Build GA + EXE 47 MB | `build_opal.spec` | ✅ 8/8 |
| V1010 | Edge LLM Q4_K_M (:11435) | `edge/edge_llm.py` | ✅ 9/9 |
| V1020 | Router 3 providers | `kernel/llm_router.py` | ✅ 6/6 |
| V1040 | Installeurs PS5.1 + GUI PyQt6 | `install_gaia_opal.{ps1,cmd}` + `ui/gaia_installer.py` | ✅ 5/5 |
| V1110 | Service Windows 24/7 | `edge/gaia_service.py` | ✅ 6/6 |
| V1200 | Updater diff binaire | `core/updater.py` | ✅ 5/5 |
| V1300 | Code Signing RSA-4096 (Trust=0) | `certs/` + `scripts/sign_gaia_exe.py` | ✅ 7/7 |
| V1310 | CI/CD GitHub Actions | `.github/workflows/build.yml` | ✅ 5/5 |
| V1450 | Frigate Bridge RTSP→EventBus | `kernel/frigate_bridge.py` | ✅ 5/5 |
| V1510/V1520 | Orchestrateur fallback + LLM | `kernel/orchestrator.py` | ✅ 7/7 |
| V1600 | UI Dashboard + GUI Installer | `ui/frigate_dashboard.py` / `ui/gaia_installer.py` | ✅ 5/5+5/5 |
| V1700 | Auto-bootstrap HKCU (zero UAC) | `scripts/gaia_autoboot.bat` | ✅ 4/4 |
| V1800 | LLM streaming chunks | `edge/llm_streamer.py` | ✅ 6/6 |
| V1900 | Mesh UDP EventBus + bind_ip | `kernel/transport.py` + `edge/node_agent.py` | ✅ 5/5 |

**Chaîne** : USB Camera → FFmpeg → mediamtx → Frigate → EventBus → Orchestrateur → qwen/Edge LLM → UI Dashboard → Autoboot → EXE signé → Mesh UDP.

**Vérification ad-hoc** : 15/15 modules cités existent réellement dans le dépôt (test `-e` confirmé, commit `bdc6923`).

---

## 🎓 Formation développeur (gratuite, en français)

Parcours ultra-complet : **Python · Git · projets · conception de systèmes** (CS50P, freeCodeCamp, 7 annexes, programme 12 mois).

| Ouvrir | Lien |
|--------|------|
| **Accueil HTML** | [`docs/formation/index.html`](docs/formation/index.html) |
| **Parcours complet** | [`docs/formation/parcours-developpeur-complet.html`](docs/formation/parcours-developpeur-complet.html) |
| **PDF (28 pages)** | [`docs/formation/exports/Gaia-Formation-Developpeur-Complet.pdf`](docs/formation/exports/Gaia-Formation-Developpeur-Complet.pdf) |

### Aperçu en ligne (sans installation)

- [Accueil formation](https://htmlpreview.github.io/?https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/main/docs/formation/index.html)
- [Parcours complet](https://htmlpreview.github.io/?https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/main/docs/formation/parcours-developpeur-complet.html)

### Sur votre machine

```bat
start docs\formation\index.html
```

---

## 📖 Présentations & guides (PDF)

| PDF | Pages | Contenu |
|-----|-------|---------|
| [**Ergonomie**](docs/presentation/exports/Gaia-Opal-Presentation-Ergonomie.pdf) | **15** | **Matrice 21 modules · fiches par tier · screenshots** |
| [**Tuto fonctionnement**](docs/presentation/exports/Gaia-Opal-Tuto-Fonctionnement.pdf) | **32** | Mode simple, ambiances, 21 modules illustrés |
| [**Guide famille**](docs/presentation/exports/Gaia-Opal-Presentation-Famille.pdf) | 29 | Compagnon vivant, démo, limites réelles |
| [**Guide entreprise**](docs/presentation/exports/Gaia-Opal-Presentation-Entreprise.pdf) | 30 | Trust, ops, 21 modules métier |
| [**Modes novice/expert**](docs/presentation/exports/Gaia-Opal-Modes-Novice-Expert.pdf) | 6 | Bascule simple ↔ expert |
| [**Interfaces**](docs/presentation/exports/Gaia-Opal-Interfaces-21-modules.pdf) | 32 | Wireframes + tutoriels + Trust code |

### Générer en un clic

```bat
Creer-Presentation-Ergonomie.bat      REM PDF comparaison ergonomique
Creer-Tuto-Fonctionnement.bat         REM tutoriel illustré complet
Creer-Bureau-Presentation.bat         REM raccourcis + copies Bureau
```

### Guides Markdown / HTML

| Ressource | Description |
|-----------|-------------|
| [`docs/tuto/TUTO-FONCTIONNEMENT.md`](docs/tuto/TUTO-FONCTIONNEMENT.md) | Tutoriel illustré v1.2 (source) |
| [`docs/tuto/MODE-NOVICE.md`](docs/tuto/MODE-NOVICE.md) | Pas à pas mode simple & expert |
| [**Galerie Orange Rouille**](ui/themes.py) | **Tokens thème Orange Rouille homogènes** |
| [`docs/tuto/screenshots/`](tuto/screenshots/) | Screenshots tutoriel (01–06) |
| [`docs/COMPAGNON-VIVANT.md`](docs/COMPAGNON-VIVANT.md) | Ambiances compagnon vivant |
| [`docs/presentation/MODULES-UTILISATEUR.md`](docs/presentation/MODULES-UTILISATEUR.md) | Guide par module (Mermaid) |
| [`docs/presentation/index.html`](docs/presentation/index.html) | Présentation navigateur |
| [`docs/validation/screenshots/`](docs/validation/screenshots/index.html) | Galerie captures modules expert |
| [`docs/validation/screenshots/minimal-ui/`](docs/validation/screenshots/minimal-ui/index.html) | **Galerie interface minimaliste** |

---

## 🛠️ ToolRegistry

~**523 outils** auto-découverts au boot (`kernel/tool.py` : `modules/` + `kernel/` + `skills` + manifest + aliases). Inventaire : `REGISTRE.md`, `apps/tool_catalog.py`.

> **Cohérence & perf** (branche `audit-coherence-v1`) :
> - **Lazy scan** : le registre s'instancie en ~0 ms ; le scan complet (523 outils) ne se déclenche qu'au 1er accès (`get`/`find`/`count`).
> - **Index O(1)** : `tools_by_category(cat)` / `tools_by_tag(tag)` / `find(category=, tag=)` utilisent un index dict (pas de scan linéaire).
> - **Tags auto** : chaque outil est tagué par sa catégorie + son module source (ex. `frigate_bridge`).
> - Le scanner exclut les re-exports `typing`/`builtins` et **désambiguïse** les collisions de nom (ex. `generate`, `list_cameras`, `status`, `query`, `notify`) → `module__nom`. Le 1er enregistré garde son nom ; les suivants deviennent `module__nom`. 7 alias exposent la même fonction sous 2 noms (`crg_build`/`build_or_update`, `omniroute`/`route`, `orca_spawn`/`spawn_fleet`, …) — conservés volontairement.

---

## 🌐 Réseau · Courriel · Cluster · Mobile

- **Réseau** : SIM / matériel réel / Forcer (Trust=0) — `apps/network/panel.py` + `modules/wifi_force_recovery.py` (V223) + `core/network_sweep.py` (V224)
- **Courriel** : brouillons + SMTP · **Microsoft Graph** (OAuth v1.1.1) · OAuth QR (V228)
- **Cluster RJ45** : `10.0.0.1` ↔ `10.0.0.2` (PC Puissance ↔ Mini-PC)
- **Mobile** : sync agenda/contacts (V225), sync iPhone (V227), notifications (V226), backup chiffré (V229)
- **Vision** : interface 3D webcam (V230), vocal offline (V231)

Détails : [`docs/CONFIG.md`](docs/CONFIG.md), [`docs/OAUTH-V1.1.md`](docs/OAUTH-V1.1.md)

---

## 📂 Arborescence (résumé)

```text
Gaia-Supervisor/
├── gaia_opal.py              ★ UI native (modes simple/expert)
├── ui/novice_home.py         ★ Mode simple — chat + ambiances
├── core/module_ergonomics.py ★ Comparaison 32 apps
├── core/companion_vibes.py   ★ Ambiances compagnon vivant
├── core/network_sweep.py     ★ V224 scan réseau Mesh
├── core/security_audit.py    ★ V235 audit sécurité continu
├── modules/wifi_force_recovery.py ★ V223 forçage réseau
├── modules/multi_llm_orchestrator.py ★ V201 orchestration multi-modèles
├── modules/sync_agenda.py    ★ V225 sync agenda/contacts
├── modules/mobile_sync.py     ★ V227 sync iPhone Mesh
├── modules/notifications.py  ★ V226 notifications push
├── modules/oauth_qr.py       ★ V228 OAuth QR device-code
├── modules/backup_mobile.py  ★ V229 backup chiffré
├── modules/vision_3d.py      ★ V230 vision 3D webcam
├── modules/voice_assistant.py ★ V231 vocal offline
├── modules/settings_hub.py   ★ V232 paramètres unifiés
├── modules/autonomy_suite.py ★ V236 suite autonomie IA
├── modules/product_suite.py  ★ V237 produits finaux (PWA, API, build v3)
├── apps/                     30 panneaux (vue simple GAIA_SIMPLE_UI)
├── docs/presentation/        Guides HTML + PDF exports
├── docs/tuto/                Tutoriels illustrés + screenshots
└── build_opal.spec           → dist/Gaia-Opal-<version>/Gaia-Opal-<version>.exe
```

---

## 🧪 Tests

```bat
Lancer-Tests-GUI.bat              rem 30 panneaux PyQt6
Lancer-Phase-Correction.bat       rem validation phases + modules
Lancer-Benchmark.bat              rem boucle complète
pytest tests/test_module_ergonomics.py
```

Nouveaux tests V201→V237 (15 modules, 5/5 chacun) :
```bat
pytest tests/test_v201_multi_llm_orchestrator.py tests/test_v223_wifi_force.py ^
      tests/test_v224_network_sweep.py tests/test_v225_sync_agenda.py ^
      tests/test_v226_notifications.py tests/test_v227_mobile_sync.py ^
      tests/test_v228_oauth_qr.py tests/test_v229_backup_mobile.py ^
      tests/test_v230_vision_3d.py tests/test_v231_voice_assistant.py ^
      tests/test_v232_settings_hub.py tests/test_v235_security_audit.py ^
      tests/test_v236_autonomy_suite.py tests/test_v237_product_suite.py
```

---

## 📚 Documentation

| Document | Contenu |
|----------|---------|
| [**docs/README.md**](docs/README.md) | Index documentation |
| [docs/GETTING-STARTED.md](docs/GETTING-STARTED.md) | Installation et lancement |
| [docs/ROADMAP-UI-NOVICE-EXPERT.md](docs/ROADMAP-UI-NOVICE-EXPERT.md) | Feuille de route UI v1.2 |
| [docs/PHASES-CORRECTION-LIMITES.md](docs/PHASES-CORRECTION-LIMITES.md) | Plan correction limites |
| [CHANGELOG.md](CHANGELOG.md) | Historique des versions |

---

*Gaia-OS v10.0.0-opal-gaiafinal · 32 apps · mode simple + expert · 7 agents · offline-first · Mesh RJ45 · mobile iPhone · autonomie IA · sécurité Trust=0*
