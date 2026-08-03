# Présentation — Fonctionnalités, possibilités & outils Gaia

*Source de vérité runtime : branche Opal native (plus de `:8001`).  
Inventaire outils : ToolRegistry ≈ **100+ outils métier** utiles (sur ~154 entrées scannées, hors classes/noise).  
Hub UI : **14 apps** Gaia-Opal.*

---

## 1. Vue d’ensemble

```
                    ┌─────────────────────────────┐
                    │     UTILISATEUR (toi)        │
                    │  Lancer-GaiaOpal-Avec-Ollama │
                    └──────────────┬──────────────┘
                                   │
                    ┌──────────────▼──────────────┐
                    │     Gaia-Opal (PyQt6)        │
                    │     14 apps + Trust=0        │
                    └──────────────┬──────────────┘
                                   │
              ┌────────────────────┼────────────────────┐
              ▼                    ▼                    ▼
        ToolRegistry          Ollama local         Modules métier
        (outils Gaia)       127.0.0.1:11434      wifi, mail, vision…
```

| Acteur | Rôle | Ce qu’il peut faire |
|--------|------|---------------------|
| **Utilisateur** | Pilote interactif | Ouvrir les apps, confirmer les actions sensibles, parler / voir / planifier |
| **Gaia (agent)** | Compagnon local | Utiliser le ToolRegistry, chat LLM, RAG, rêves, code, notifications |
| **Kernel Gaia-OS** | Boot + services | `os.py native` → Opal ; eventbus, nodes, audit |

---

## 2. Pour l’utilisateur — Hub Gaia-Opal (14 apps)

| App | Icône | Ce que tu peux faire | Outils / modules derrière |
|-----|-------|----------------------|---------------------------|
| **Cube** | 🧊 | Dashboard central, vue d’accueil | UI `ui_cube` |
| **Chat** | 💬 | Parler à Ga-ia (LLM local Ollama) | `gaia_chat`, LiteLLM / ollama |
| **Fichiers** | 📁 | Docs, RAG, snapshots mémoire | vault / RAG / archive |
| **Terminal** | ⚙ | Appeler un outil par nom (allowlist Trust=0) | ToolRegistry (sans `force` / `confirm_send`) |
| **Agenda** | 📋 | Ajouter / basculer / supprimer / overview | `agenda_*`, daily_agent |
| **Réseau** | 🌐 | Scan / connect Wi‑Fi ; scan / pair / sync BT | `wifi_*`, `bt_*` (+ dialogue force) |
| **Courriel** | � pair / sync BT | `wifi_*`, `bt_*` (+ dialogue force) |
| **Courriel** | ✉ | Brouillon puis **Oui** pour envoyer | `draft`, `confirm_send` + jeton HMAC |
| **3D** | 🧊 | Générer une pièce STL depuis un prompt | `generate` (gaia_3d) |
| **Rêves** | 💭 | Lancer / lire / illustrer les rêves Gaia | `dream_*`, `illustrate` |
| **Santé** | 💚 | Diagnostic matériel, présence, télémétrie | `diagnose`, presence, health |
| **GitHub** | 🐙 | Chercher / infos / clone-pull local | `search_repos`, `repo_info`, `clone_or_pull` |
| **Vision** | 👁 | Caméras, seuil facial | face_engine / vision tools |
| **Voix** | 🔊 | TTS Piper, feedback voix | `speak`, `apply_feedback` |
| **Maison** | 🏠 | Domotique locale (liste / toggle) | `list_devices`, `toggle` |

### Actions utilisateur → confirmation humaine (Trust=0)

| Action | Qui confirme | Mécanisme |
|--------|--------------|-----------|
| Envoi mail | Toi (Oui dans Courriel) | Jeton HMAC single-use `confirm_send` |
| Wi‑Fi `force` | Toi (dialogue Réseau) | Jeton HMAC `force` |
| BT force / inconnu | Toi (dialogue) | `needs_confirm` (+ force UI) |
| Terminal mutatif | **Bloqué** | Refuse `force`, `confirm_send`, `module.function` |
| OAuth tokens | Stockage sécurisé | Pas de plaintext (keyring / DPAPI / AES) |

---

## 3. Pour Gaia — capacités & possibilités

| Domaine | Possibilités | Exemples d’outils |
|---------|--------------|-------------------|
| **Conversation** | Chat local, salutations, historique | `chat`, `complete`, `append`, `build_greeting` |
| **Raisonnement structuré** | JSON contraint, routage NL→app | `structured_generate`, `choice_generate`, `route_nl` |
| **Agenda / quotidien** | CRUD agenda, due now, agent consigne | `agenda_add/list/toggle/del`, `ask_agent` |
| **Réseau** | Wi‑Fi, BT, LAN, whitelist, intrusions | `wifi_scan/connect`, `bt_*`, `intrusions`, `mark_known` |
| **Courriel** | Brouillon ; envoi seulement avec jeton | `draft`, `confirm_send`, `test_connection` |
| **Vision / présence** | Faces, seuil, notifications entrée/sortie | `mcp_face_recognize`, `entry_event`, `exit_event` |
| **Voix** | TTS Piper, feedback | `speak`, `apply_feedback` |
| **Créatif** | Rêves, illustration | `dream_cycle`, `illustrate` |
| **3D** | Génération STL | `generate` |
| **Code** | Générer / standardiser / scaffold | `gen_code`, `standardize_*`, `scaffold_module` |
| **Recherche** | GitHub + analyse locale | `search_repos`, `analyze_local`, `vault_query` |
| **Mémoire / RAG** | Vault, crawl+index | `vault_query`, `crawl_and_index`, `mcp_rag_search` |
| **Système** | Diag, nodes, audit, backup | `diagnose`, `nodes_*`, `gaialyzer`, `backup` |
| **Maison** | Domotique offline | `list_devices`, `toggle` |
| **Notifications** | Push ntfy (si configuré) | `notify`, `intrusion_event` |
| **Autonomie** | Boucle agent (observ→raison→act→verify) | `get_agent_loop`, `start_autonomy_thread` |
| **MCP** | Outils distants optionnels (port **8765**) | `mcp_rag_search`, `mcp_generate_response`, … |

---

## 4. Catalogue outils (par domaine métier)

> Liste filtrée des outils **actionnables** (snake_case). Le scan brut peut aussi exposer des classes — non listées ici.

### Réseau & Bluetooth
| Outil | Usage |
|-------|--------|
| `wifi_scan` / `wifi_networks` / `wifi_status` | Voir les réseaux / état |
| `wifi_connect` / `wifi_disconnect` | Connecter / couper (force → jeton) |
| `bt_scan` / `bt_status` / `bluetooth_devices` | Découvrir / état BT |
| `bt_pair` / `bt_sync` / `bt_connect` / `bt_disconnect` | Gérer appareils |
| `connected_devices` / `identify_device` / `intrusions` / `mark_known` | LAN & confiance |

### Communication
| Outil | Usage |
|-------|--------|
| `draft` | Préparer un mail (pas d’envoi) |
| `confirm_send` | Envoyer **après** Oui UI + jeton |
| `test_connection` / `save_credentials` | IMAP / secrets chiffrés |
| `delete_message` | Trash (jeton UI) |

### Agenda & agent
| Outil | Usage |
|-------|--------|
| `agenda_add` / `agenda_list` / `agenda_toggle` / `agenda_del` / `agenda_update` | Gérer le planning |
| `agenda_due_now` / `agenda_dedup` | Rappels / nettoyage |
| `ask_agent` | Consigne → LLM local |

### Vision, voix, créatif, 3D
| Outil | Usage |
|-------|--------|
| `speak` / `apply_feedback` | TTS + réglage voix |
| `dream_cycle` / `dream_last` / `dream_all` / `illustrate` | Rêves + image |
| `generate` | Pièce 3D |
| `scan` (USB/cam) / seuils face | Matériel vision |

### Code, GitHub, mémoire
| Outil | Usage |
|-------|--------|
| `gen_code` / `standardize_file` / `standardize_project` / `scaffold_module` | Code |
| `search_repos` / `repo_info` / `clone_or_pull` / `analyze_local` | GitHub local |
| `vault_query` / `crawl_and_index` | Connaissance / crawl |

### Système & cluster
| Outil | Usage |
|-------|--------|
| `diagnose` / `gaialyzer` / `eventbus_history` | Santé & audit |
| `nodes_list` / `nodes_healthcheck` | Topo RJ45 / nœuds |
| `backup` / `verify_backup` | Intégrité |
| `list_devices` / `toggle` | Domotique |
| `notify` + events présence | Alertes |

### LLM / pipelines (Maj1)
| Outil | Usage |
|-------|--------|
| `chat` / `complete` / `chat_on` | LiteLLM → Ollama |
| `structured_generate` / `choice_generate` / `route_nl` | Outlines |
| `bootstrap_fewshot` / `get_lm` | DSPy (local) |
| `proxy_for` / `apply_to_env` / `status` | Proxy runtime |

---

## 5. Ce que l’utilisateur pilote vs ce que Gaia enchaîne

| Scénario | Utilisateur | Gaia |
|----------|-------------|------|
| Discuter | Ouvre **Chat**, tape / parle | Répond via Ollama local |
| Planifier la journée | App **Agenda** (boutons) | Peut `agenda_*` / `ask_agent` |
| Se connecter au Wi‑Fi | Scan → Connecter → Oui si force | N’envoie pas de jeton toute seule |
| Envoyer un mail | Brouillon → **Confirmer envoi** Oui | Prépare `draft` ; `confirm_send` seulement avec jeton UI |
| Explorer le réseau BT | Scan / Pair / Sync | Propose ; force = confirmation |
| Générer du 3D / rêve | Boutons Studio3D / Rêves | `generate` / `dream_cycle` / `illustrate` |
| Diagnostiquer le PC | App Santé | `diagnose`, présence, télémétrie |
| Appeler un outil rare | Terminal (noms autorisés) | ToolRegistry complet côté agent (hors mutatifs Trust=0) |
| Autonomie longue | Active le contexte agent (si branché) | `agent_loop` observe→raison→act→verify |

---

## 6. Lancer & limites

| Élément | Valeur |
|---------|--------|
| Entrypoint | `Lancer-GaiaOpal-Avec-Ollama.bat` → `os.py native` → `gaia_opal.py` |
| UI web `:8001` | **Désactivée** (escape dev : `GAIA_ALLOW_WEB=1`) |
| Ollama | `http://127.0.0.1:11434` (PC local) |
| MCP optionnel | Port **8765** (`mcp_port`) |
| Mode test | `GAIA_SIM=1` + `scripts/bench_features.py` / `pytest tests/` |
| Données | Offline-first ; secrets hors plaintext |

---

## 7. Carte rapide « où cliquer »

| Je veux… | App Opal |
|----------|----------|
| Parler à Gaia | Chat |
| Voir l’état global | Cube / Santé |
| Gérer mon planning | Agenda |
| Wi‑Fi / Bluetooth | Réseau |
| Écrire / envoyer un mail | Courriel |
| Chercher un repo | GitHub |
| Générer un objet 3D | 3D |
| Lire les rêves de Gaia | Rêves |
| Caméra / visage | Vision |
| Faire lire un texte | Voix |
| Allumer une lampe (domotique) | Maison |
| Appeler un outil nommé | Terminal |
| Docs / mémoire | Fichiers |

---

*Document généré pour le hub Opal natif — voir aussi `docs/ENTRYPOINTS.md`, `README.md`, `TEST_LOG.md`.*
