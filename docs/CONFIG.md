# Configuration — Gaia-OS

## Racine des données (`GAIA_BASE`)

Source unique : `core/gaia_common.py` → `GAIA_BASE`, `CONFIG_PATH`.

### Ordre de détection

| Priorité | Source |
|----------|--------|
| 1 | Variable d'environnement **`GAIA_BASE`** |
| 2 | Racine du dépôt (si `gaia_opal.py` ou `os.py` présents) |
| 3 | Windows : **`%SystemDrive%\Gaia`** si le dossier existe (ex. `C:\Gaia`) |
| 4 | Override Windows : **`GAIA_BASE_WINDOWS`** |
| 5 | Fallback : racine du dépôt |

`Lancer-GaiaOpal.bat` / `scripts/launch-gaia-opal.sh` définissent `GAIA_BASE` sur le dossier du dépôt s’il n’est pas déjà exporté.

Linux (repli crash_guard si aucun dépôt détecté) : **`$HOME/Gaia`**.  
Override Windows : **`GAIA_BASE_WINDOWS`**.

---

## Fichier `config/gaia.json`

Chemin : `{GAIA_BASE}/config/gaia.json`  
API : `gc.cfg(key)` / `gc.set_cfg(key, value)` — schéma `DEFAULTS` dans `gaia_common.py`.

### Clés principales

| Clé | Défaut | Description |
|-----|--------|-------------|
| `base` | `GAIA_BASE` | Racine données (miroir) |
| `chat_model` | `nemotron-nano:9b` | Modèle chat |
| `voice_model` | `qwen2.5:14b-instruct-q4_K_M` | Voix |
| `vision_model` | `gemma4:12b` | Vision |
| `embedding_model` | `nomic-embed-text:latest` | RAG |
| `ollama_base` | `http://127.0.0.1:11434` | URL Ollama |
| `server_port` | `8001` | Port web legacy |
| `server_host` | `127.0.0.1` | Hôte web legacy |
| `node_pc_ip` | — | IP nœud puissance (`10.0.0.1`) |
| `node_minipc_ip` | — | IP Mini-PC (`10.0.0.2`) |
| `smtp_host` / `smtp_port` | gmail défaut | Courriel sortant |
| `imap_host` / `imap_port` | gmail défaut | Courriel entrant |
| `oauth_ui_enabled` | `false` | Active OAuth Microsoft (aperçu v1.1) |
| `user_display_name` | — | Identité affichée dans l'UI |

Chemins dérivés : `base_faces`, `base_models`, `base_memory`, `base_docs`, etc.

### Exemple minimal

```json
{
  "base": "C:\\Gaia",
  "node_pc_ip": "10.0.0.1",
  "node_minipc_ip": "10.0.0.2",
  "ollama_base": "http://127.0.0.1:11434"
}
```

Linux / Omarchy : `"base": "/home/vous/Gaia"` (ou le chemin du clone). Ollama LAN : `"ollama_base": "http://10.0.0.1:11434"` si le LLM tourne sur le PC-Puissance.

Réseau / mesh / ports (RJ45, UDP 15050 vs JSON 8701, rust-core `:8080`) : **[RESEAU-ET-COMM.md](RESEAU-ET-COMM.md)**.

Clés cluster souvent présentes dans les exemples Mini-PC / `config/gaia.json.example` (pas toutes dans `DEFAULTS`) :

| Clé | Exemple | Note |
|-----|---------|------|
| `self_ip` / `peer_ip` | `10.0.0.2` / `10.0.0.1` | Mini-PC cluster |
| `transport_port` / `peer_port` | `8701` | Clés JSON / audit / heartbeat HTTP (`DEFAULTS`) — **≠** bind UDP `GaiaTransport` (15050) |
| `heartbeat_interval` | `5.0` | Ping mesh (s) |
| `qdrant_enabled` | `false` (`DEFAULTS`) / `true` (`gaia.minipc.json`) | Off sauf profil Mini-PC |
| `mqtt_enabled` | `false` | Pas de client MQTT dans `requirements.txt` |
| `ntfy_base` | `http://10.0.0.1:2586` | ntfy auto-hébergé — **pas** rust-core `:8080` |

---

## Variables d'environnement

| Variable | Effet |
|----------|--------|
| `GAIA_BASE` | Racine données |
| `GAIA_BASE_WINDOWS` | Fallback Windows si pas de dépôt |
| `GAIA_ALLOW_WEB` | `1` = autorise le web chat (`core.web_chat`) |
| `GAIA_WEB_LEGACY` | `1` = uvicorn `supervisor.py` au lieu de `core.web_chat` |
| `GAIA_WHATSAPP_SEND` | `1` = autorise un POST WhatsApp réel (sinon contrat dry-run) |
| `GAIA_STANDALONE` | `1` = mesh coupé, Ollama localhost (`gaia_opal_run.py`) |
| `GAIA_MESH_DISABLED` | Positionné par standalone |
| `GAIA_TRANSPORT_PORT` | Port UDP `kernel/transport.py` (défaut **15050**). Ne pas le poser à 8701 (remap UDP) |
| `GAIA_MESH_PORT` | `edge/node_agent.py` (défaut **15050**) |
| `GAIA_LAUNCHER_OWNS_UI` | `1` = `gaia_opal_run.py` lance `gaia_opal.py` ; `os.py native` ne double pas l’UI |
| `GAIA_PYTHON` | Interpréteur forcé (même `sys.executable` venv pour toute la chaîne) |
| `GAIA_NET_BACKEND` | `windows` (auto si netsh) ou `unavailable` — plus de SIM auto |
| `GAIA_ALLOW_SIM` | `1` uniquement pour tests dev (Wi-Fi/BT simulés) |
| `GAIA_SKIP_OLLAMA` | `1` = pas de check Ollama au lancement |
| `GAIA_SKIP_GUI_TESTS` | `1` = skip tests PyQt6 |
| `GAIA_AUTOPILOT` | `0` = kill-switch Autopilot |
| `GAIA_OAUTH_UI` | `1` = active l'onglet OAuth Microsoft (aperçu v1.1) |
| `GAIA_NATIVE` | Script UI pour `os.py` (défaut `gaia_opal.py`) |
| `QT_QPA_PLATFORM` | `offscreen` pour tests headless PyQt6 (les deux OS). Ne pas forcer `xcb` / `DISPLAY=:1` sur un bureau Omarchy. |

---

## Fichiers d'état

| Fichier | Contenu |
|---------|---------|
| `state/network_sim.json` | Wi‑Fi/BT simulés |
| `state/network_backend_pref.json` | Préférence SIM / matériel |
| `config/email.json` | Identifiants chiffrés (optionnel) |
| `config/oauth.json` | Client IDs OAuth (v1.1) |

---

## Contrat API (modules web legacy)

Toujours via `gaia_common` :

```python
ok(data=...)   # {"ok": True, ...}
err("message") # {"ok": False, "error": "..."}
```
