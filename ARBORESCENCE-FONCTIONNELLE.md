# 🌳 Arborescence fonctionnelle — Gaia-Supervisor (Gaia-OS + Gaia-Opal)

> **Source de vérité** : `apps/registry.py` (**32 apps**) + `kernel/` + `modules/` + `core/`
> **Généré le** : 2026-08-12 · **Audit** : 1007 `.py` compilent, pings RJ45 + Ollama ✅
> **Légende** : 🟢 quotidien · 🎨 créer · 📬 comm (Trust) · 🏠 maison · 🚀 avancé · 🔧 technique

---

## 🧊 1. Point d'entrée (boot)

```
git clone git@github.com:Eliian3009/Gaia-Supervisor
        │
        ▼
gaia_opal_run.py  ── resolve GAIA_BASE (env > gaia.json['base'] > repo)
        │              + crash_guard + re-exec venv (.venv/Scripts/python.exe)
        │              + boot_splash + HiDPI PassThrough
        ▼
os.py  ── boot_os(root, discover=True)  → kernel (services, ToolRegistry)
        │              + start_supervisor (relance auto enfants ×3)
        ▼
gaia_opal.py  ── GaiaOpalWindow (PyQt6)
        ├── Mode NOVICE (cube + chat Ga-ia + ambiances + média)
        └── Mode EXPERT (24 modules groupés + tiroirs ⚡🎨)
```

**Conséquence** : si `GAIA_BASE` non défini → retombe sur racine repo (portable). Si PyQt6 absent → re-exec dans `.venv`. Si kernel échoue → **mode dégradé UI seule** (banner rouge).

---

## 📱 2. Modes & navigation

| Élément UI | Bouton / Action | Conséquence |
|-----------|----------------|-------------|
| Header | `🧊 Ga-ia` | Bascule mode novice (chat plein écran) |
| Header | `ModeSwitch` (Novice ↔ Expert) | `_apply_ui_mode()` → reconstruit sidebar / cache cube |
| Header | `⚡` (tiroir status) | Ouvre `StatusColumn` (état 2 nœuds, creations) |
| Header | `🎨` (tiroir creations) | Ouvre `LiveCreations` (galerie générée) |
| AgentRail | Chips agents (auto/chat/créa/…) | `_on_agent_selected` → ouvre module primaire + sync combo |
| ModuleChipBar | Chips modules (24) | `module_requested(idx)` → `_switch_panel` (lazy-load) |
| StatusColumn | `module_requested` | Ouvre le module lié à l'event |
| ClusterIndicator | Poll 5 s | Ping `10.0.0.2` (Mini-PC) → LED verte/rouge |

---

## 💬 3. Apps — boutons & conséquences

### 🧊 cube / gaia_hub (Accueil + Chat Ga-ia)
| Bouton | Conséquence |
|--------|-------------|
| `Envoyer` / Entrée | `GaiaAgent.process(text)` → `nl_intents` route → tool Ollama → bulle réponse |
| `Autonome` (toggle) | `autopilot on/off` → `core/autopilot.py` (Trust=1 si ON) |
| `Mode` switch | Bascule novice/expert |
| `Ambiance` (vibes) | Change `companion_vibes` → suggestions adaptées |

### 💬 chat
| Bouton | Conséquence |
|--------|-------------|
| `Envoyer` | `gaia_chat.GaiaChatPanel` → Ollama `chat_model` (huihui-4:8b) → historique |
| `Outils` | Affiche le ToolRegistry dispo (151 outils) |

### 🎨 creation_hub
| Bouton | Conséquence |
|--------|-------------|
| `Ouvrir studio images →` | `open_app_requested("imagegen")` |
| `Ouvrir retouche →` | `imagegen` + HF Spaces |
| `Ouvrir Voix / TTS →` | `voice` |
| `Ouvrir galerie →` | `live_creations` |

### 🖼 imagegen
| Bouton | Conséquence |
|--------|-------------|
| `Générer` | `modules/image_gen.py` → Ollama/HF → `GEN_DIR/memory/generations/*.png` |
| `Variante (seed +1)` | Relance avec seed incrémental |
| `Effacer prompt` | Vide le champ |

### 💭 dreams
| Bouton | Conséquence |
|--------|-------------|
| `Générer rêve` | `modules/gaia_dreams.py` → LLM → `memory/dreams/*.png` (illustré) |

### 🧊 studio3d
| Bouton | Conséquence |
|--------|-------------|
| `✨ Générer STL` | `modules/gaia_3d.py` → CadQuery (sandbox) → `models/*.stl` |
| `↻ Modèles` | Recharge la liste des STL existants |

### 🔊 voice
| Bouton | Conséquence |
|--------|-------------|
| `Parler` / `Écouter` | `modules/voice_assistant.py` (whisper + edge-tts, 100% local) |
| `TTS` | Synthèse vocale du texte saisi |

### 📅 agenda
| Bouton | Conséquence |
|--------|-------------|
| `◀ / ▶ / Aujourd'hui` | Navigation mois calendrier |
| `➕ Ajouter` | Crée event → `D:\Gaia\agenda\*.json` (via `gc.cfg`) |
| `✏ Modifier` / `🗑` | Édite/supprime event |
| `⬇ Google` / `⬆ Google` | Sync OAuth (Trust=0 : confirm token) |
| `Connecter` | OAuth Google (device-code) |

### ✉ mail
| Bouton | Conséquence |
|--------|-------------|
| `Créer brouillon` | `modules/email_client.py` → brouillon local |
| `Confirmer l'envoi…` | **Trust=0** : `QMessageBox` + `confirm_tokens` HMAC → SMTP |
| `Sync brouillons Graph` | Microsoft Graph (OAuth v1.1) |
| `Connecter Microsoft…` | OAuth QR (`oauth_qr.py`) |
| `Révoquer` | Supprime token chiffré |
| `Tester la connexion` | Ping IMAP/SMTP |

### 📁 files
| Bouton | Conséquence |
|--------|-------------|
| `Indexer` | `modules/rag_docs.py` → FAISS/Qdrant (`rag_top_k`) |
| `Rechercher` | `query` → `modules/memory_store.py` |

### 🧠 knowledge
| Bouton | Conséquence |
|--------|-------------|
| `Ajouter au savoir` | `modules/learning_log.py` → mémoire |
| `Indexer tout` | Re-index docs → `memory_vault/` |

### 🌐 network
| Bouton | Conséquence |
|--------|-------------|
| `Scanner` | `core/network_sweep.py` (ARP/ping, ports Mesh) |
| `Connecter` / `Déconnecter` | Wi-Fi (native Windows, offline) |
| `Brut` | Affiche sortie brute |
| `Trust` toggle | `core/trust_guard.py` niveau 3 |

### 📶 connection_hub
| Bouton | Conséquence |
|--------|-------------|
| `⚡ Automatiser` | Scan + analyse réseau auto |
| `Analyse avancée` | `network_sweep` complet |
| `Appairage assisté (forcé)` | **Trust=0** : `wifi_force_recovery.py` |
| `Analyser USB` | `modules/usb_watch.py` |
| `Reprogrammer caméra` | `modules/cam_ext.py` (firmware signé/hash) |

### 🏠 home (domotique)
| Bouton | Conséquence |
|--------|-------------|
| `Toggle device` | `modules/domotic.py` → Home Assistant REST (si config) |

### 📡 sense (RuView présence SIM)
| Bouton | Conséquence |
|--------|-------------|
| `Rafraîchir` | `modules/presence.py` → état présence |

### 🌍 world (WorldMonitor SIM)
| Bouton | Conséquence |
|--------|-------------|
| `Brief` | `modules/worldmonitor_feed.py` → brief agrégé |

### 👁 vision
| Bouton | Conséquence |
|--------|-------------|
| `Démarrer caméra` | `kernel/gaia.py` → capture → `face_engine` (reco) |
| `Seuil facial` | Ajuste sensibilité `face_consolidate` |

### 🚀 autopilot
| Bouton | Conséquence |
|--------|-------------|
| `Ajouter objectif` | `modules/agent_loop.py` → file `Observer→Reason→Act→Verify` |
| `Lancer` | `autonomy_suite` (Trust=1 si Autopilot ON) |

### 🧩 skills
| Bouton | Conséquence |
|--------|-------------|
| `Exécuter skill` | `core/skills.py` → ToolRegistry / Jarvis portable (opt-in) |

### 🐋 fleet (Orca multi-goals)
| Bouton | Conséquence |
|--------|-------------|
| `Nouveau but` | `modules/orca_orchestrator.py` → multi-agent |

### 📦 deploy (Openship SIM)
| Bouton | Conséquence |
|--------|-------------|
| `Déployer` | `modules/openship_deploy.py` (SIM, pas réel) |

### ⚙ terminal
| Bouton | Conséquence |
|--------|-------------|
| `Exécuter` | Appel direct ToolRegistry (`core/tool.py`) |

### 🕸 codegraph
| Bouton | Conséquence |
|--------|-------------|
| `Analyser` | `modules/code_reviewer.py` → impact radius |

### 💚 health
| Bouton | Conséquence |
|--------|-------------|
| `Diagnostiquer` | `modules/hardware_diag.py` + `health_dash` |

### 🐙 github
| Bouton | Conséquence |
|--------|-------------|
| `Rechercher` | `modules/github_search.py` → clone local (`base_repos`) |
| `Métadonnées` | `modules/github.py` |

### 🎮 unreal
| Bouton | Conséquence |
|--------|-------------|
| `Piloter` | `modules/unreal_bridge.py` → Unreal Remote Control (127.0.0.1:30010) |

### 🖥 system (observabilité 2 nœuds)
| Bouton | Conséquence |
|--------|-------------|
| `Refresh` | `kernel.sysapi` → status services + nodes healthcheck |

### 📝 notes / 👤 contacts / 🔧 plugins / ⚙ settings
| Bouton | Conséquence |
|--------|-------------|
| `➕ Enregistrer` (notes) | `modules/notes_store.py` → local |
| `➕ Ajouter` (contacts) | `modules/contacts_store.py` |
| `Charger/Décharger` (plugins) | `core/plugin_loader.py` |
| `🔄 Synchroniser tout` (settings) | `modules/settings_hub.py` → comptes/OAuth/Mesh |

---

## 🔗 4. Flux d'événements (event bus)

```
Action UI ──signal PyQt──▶ GaiaOpalWindow
        │
        ├─▶ nl_intents.route()  → tool Ollama/Gaia
        ├─▶ kernel eventbus.emit("gaia.task.dispatched")
        ├─▶ NodeRegistry.dispatch → PC Puissance (IA) / Mini-PC (capture)
        └─▶ StatusColumn.refresh_stats()  (tiroir ⚡)
```

**Règle Trust** : Chat/Terminal/UI = Trust=0 (pas de mutation silencieuse). Mail/Réseau forcé = `confirm_token` (QMessageBox + HMAC). Autopilot ON = Trust=1 (mutations via `agent_loop`).

---

## 🌐 5. Cluster RJ45 (validé 2026-08-12)

| Nœud | IP | Rôle | Ping | Ollama :11434 |
|------|----|------|------|---------------|
| PC Puissance | 10.0.0.1 | GPU RTX 4070 Ti · compute lourd | ✅ | ✅ 200 |
| Mini-PC (tête) | 10.0.0.2 | Ryzen9 · capture/face/presence + edge Ollama | ✅ | ✅ 200 |
| Ce PC (Mini-PC) | 127.0.0.1 | localhost | ✅ | ✅ 200 |

**API :8001** (web/uvicorn) → fermée par défaut (mode natif). Escape dev : `GAIA_ALLOW_WEB=1 python supervisor.py`.

---

## 🧪 6. Validation (ad-hoc, preuves)

| Test | Commande | Résultat |
|------|----------|----------|
| Compile 1007 `.py` | `python -m py_compile` (loop) | ✅ 0 erreur |
| Ping RJ45 | `ping 10.0.0.1 / 10.0.0.2` | ✅ OK |
| Ollama | `GET /api/tags` sur :11434 | ✅ 200 + modèles |
| Hardcode restant | `grep D:\\Gaia` | ✅ 0 vrai (hors `gc.cfg("base", r"D:\Gaia")` fallback toléré) |
| bootstrap fix | `bootstrap.py:49` → `GAIA_BASE` dérivé | ✅ corrigé |

---

*Gaia-OS v10.0.0-opal-gaiafinal · 32 apps · novice + expert · offline-first · Mesh RJ45 · Trust=0*
