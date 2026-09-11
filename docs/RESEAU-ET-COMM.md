# Réseau et communication — ce qui est dans le dépôt

**Source de vérité :** fichiers de config et de code listés ici.  
**Pas une preuve de LAN vivant.** Aucun ping RJ45, mesh, Qdrant, rust-core ou Ollama distant n’a été mesuré dans l’audit cloud Linux (2026-09-11). Les IPs `10.0.0.x` sont des **exemples de templates**.

Index produit : [README.md](../README.md) · Config API : [CONFIG.md](CONFIG.md).

---

## 1. Plan d’adressage et rôles

Deux familles de fichiers **ne disent pas la même chose**. Ne pas les fusionner.

### Cluster visé (IPs dans les templates)

| Rôle | OS visé | IP d’exemple | Fichier qui **pose** l’IP |
|------|---------|--------------|---------------------------|
| PC-Puissance (UI PyQt6, compute, Ollama lourd) | Windows | `10.0.0.1` | `installer/config/gaia.windows.json` (`self_ip`), `gaia.json.example` (`node_pc_ip`) |
| Mini-PC (tête RAG / Qdrant / rust-core) | Linux / Omarchy | `10.0.0.2` | `config/gaia.minipc.json` (`self_ip`), `gaia.json.example` (`node_minipc_ip`) |
| Tablette (client affichage) | Linux / Omarchy | `10.0.0.10` dans `deploy/` | `installer/config/gaia.tablet.json` : `tablet_ip` **vide** `""` |
| iPhone (client mobile) | **iOS** (`deploy/iphone/`) — **chat seulement**, pas les 34 apps | `10.0.0.11` dans `deploy/` | `installer/config/gaia.mobile.json` : **pas d’IP**, `surface: chat` |

Mesh YAML `gaia_common.cfg` :

```yaml
mesh:
  nodes: [pc-puissance, mini-pc]
  gateway: "10.0.0.1"
  link_policy: "rj45_only"
```

Sous-réseau d’exemple des README `deploy/` : `10.0.0.0/24`.

### Profil installateur Omarchy ≠ Mini-PC cluster

| Fichier | `device_profile` | `node_kind` | `register_as_node` | IPs |
|---------|------------------|-------------|--------------------|-----|
| `installer/config/gaia.windows.json` | `windows` | `canonical` | `true` | `self_ip=10.0.0.1`, `peer_ip=10.0.0.2` |
| `config/gaia.minipc.json` | `minipc` | `canonical` | `true` | `self_ip=10.0.0.2`, `peer_ip=10.0.0.1` |
| `installer/config/gaia.omarchy.json` | `omarchy` | **`isolated`** | **`false`** | **aucune** |
| `installer/config/gaia.tablet.json` | `tablet` | `client` | `false` | `tablet_ip=""` |
| `installer/config/gaia.mobile.json` | `mobile` | `client` | `false` | aucune |

`gaia.omarchy.json` est un nœud **isolé** (environnement Omarchy générique). Le Mini-PC **cluster** est `config/gaia.minipc.json`.

### Aspirationnel (docs `deploy/` / `docs/PLAN-ADRESSAGE-IP.md` — **pas** dans les JSON installateur)

NAS `10.0.0.3`, caméra `10.0.0.20`, imprimante `10.0.0.50`, plage DHCP `10.0.0.100–200`, hostnames `gaia-nas` / `gaia-cam`, « iPhone sous Omarchy ».  
Matériel cité (RTX 4070 Ti, Ryzen 9, « 1 Gbps / &lt;1 ms ») : **non mesuré**.

---

## 2. Ports (défauts code / templates)

| Service | Défaut | Où c’est écrit | Activation |
|---------|--------|----------------|------------|
| Ollama | `11434` | `core/gaia_common.py` `OLLAMA_BASE_DEFAULT=http://127.0.0.1:11434` ; exemples LAN `http://10.0.0.1:11434` | Processus externe |
| API web `core.web_chat` | `127.0.0.1:8001` | `DEFAULTS server_host/server_port` | **Opt-in** `GAIA_ALLOW_WEB=1` (chat-first). Legacy : `GAIA_WEB_LEGACY=1` → `supervisor.py` |
| Gaia-Opal UI | *aucun port HTTP* | `gaia_opal.py` PyQt6 | Pas un serveur `:8080` |
| Rust Core HTTP | `0.0.0.0:8080` | `rust_core/src/cli.rs` | Binaire `gaia-rust-core` — **non compilé** dans l’audit cloud |
| Qdrant HTTP | `127.0.0.1:6333` | `DEFAULTS qdrant_url` ; compose Mini-PC | `qdrant_enabled` **false** dans `DEFAULTS` ; **true** seulement dans `config/gaia.minipc.json` |
| Qdrant gRPC | `6334` (variable compose) | `QDRANT__SERVICE__GRPC_PORT=6334` dans `deploy/mini-pc/docker-compose.yml` | **Non publié** sur l’hôte (`ports` = `6333:6333` seulement). Compose **non joué** |
| RAG HTTP | `:8000` | même compose (`gaia-rag`) | **Non joué** |
| MQTT heartbeat | `127.0.0.1:1883` | `DEFAULTS mqtt_*` | `mqtt_enabled` **false** ; **pas** de `paho-mqtt` dans `requirements.txt` |
| NATS | `nats://127.0.0.1:4222` | `bus/README.md` | `nats-py` **commenté** dans `requirements.txt` — **non testé** |
| Unreal Remote Control | `127.0.0.1:30010` | `DEFAULTS` | Pont optionnel |
| UDP mesh (code kernel) | `224.0.0.150:15050` | `kernel/transport.py` (`GAIA_TRANSPORT_PORT` défaut **15050**) | Multicast LAN TTL=2. **`DEFAULTS` n’a pas** `transport_port` |
| Clés JSON `transport_port` / `peer_port` | `8701` | `config/gaia.minipc.json`, `config/gaia.json.example` | Lues par audit/pentest (`audit_security.py`). **Pas** le bind UDP de `GaiaTransport` |
| Repli `peer_status` | `18991` | `core/observability.py` si `peer_port` absent | **Troisième** défaut — ni 8701 ni 15050. Heartbeat HTTP `http://{peer_ip}:{port}/heartbeat` |
| ntfy (défaut `gaia_common`) | `http://10.0.0.1:2586` | `DEFAULTS ntfy_base` | Auto-hébergé, **distinct** de rust-core `:8080`. `modules/notifications.py` / `gaia_notify` peuvent aussi utiliser `https://ntfy.sh`. **Non testé** en live |

SSH `:22`, SMB `:445`, Jellyfin `:8096` : cités dans d’anciens plans d’adressage — **pas** des services Gaia du dépôt.

---

## 3. Modes de lien

| Mode | Dans le dépôt | Statut |
|------|----------------|--------|
| **RJ45 direct PC ↔ Mini-PC** | `link_policy: "rj45_only"` dans `gaia_common.cfg` ; scripts pare-feu `scripts/security/configure_ollama_rj45.ps1` (**Windows only**) | Politique **déclarée**. Lien physique **non mesuré** ici |
| **Wi-Fi** | Backends `modules/network_devices.py` (netsh Windows / SIM) ; FFI `gaia_ffi.wifi_*` | Gestion **locale** de l’interface Wi-Fi du poste. **Pas** le lien cluster (`rj45_only`) |
| **Mesh `10.0.0.0/24`** | IPs d’exemple + UDP multicast `224.0.0.150` | **Aspirational** tant que rust-core / transport n’ont pas été joués sur matériel |
| **Standalone (un seul PC)** | `GAIA_STANDALONE=1` → `GAIA_MESH_DISABLED=1` (`gaia_opal_run.py`) ; lanceurs `Lancer-GaiaOpal-Standalone.bat` / `scripts/launch-gaia-opal-standalone.sh` | Code présent ; coupe le mesh, Ollama localhost |
| **Internet / Tailscale / iPhone distant** | Mentions `modules/mobile_sync.py`, `deploy/iphone/` | **Non validé** |

Benchmark `benchmark_network_simulated.py` : simulation, **pas** une mesure LAN.

---

## 4. Bus et protocoles (ce que le code fait)

```
EventBus local (Python)
    ↕  kernel/transport.py  (UDP multicast 224.0.0.150:15050)
Nœuds pc-puissance / mini-pc  (si sockets OK)

HTTP rust-core  0.0.0.0:8080   GET /health  GET /mesh/devices  POST /mesh/ping
                + /vector/* /security/token /persistence/* /ws   (JWT sur une partie)
                rôles CLI : compute | rag | display | mobile

HTTP core.web_chat  127.0.0.1:8001   opt-in GAIA_ALLOW_WEB=1 (chat-first)
                supervisor.py        GAIA_WEB_LEGACY=1

Ollama  :11434  HTTP  (chat / embeddings)

Qdrant  :6333   HTTP  (off par défaut)

NATS    :4222   bus/   (nats-py commenté — non branché dans requirements)

MQTT    :1883   clés JSON only, mqtt_enabled=false, pas de client dans requirements
```

Pont Python ↔ lib native : `modules/gaia_ffi.py` / `modules/gaia_rust_bridge.py`.  
Fichiers git : `modules/gaia_network.dll` (Windows) et `modules/libgaia_network.so` (Linux).  
Sous `GAIA_TEST_MODE=1` le FFI **ne charge pas** ces binaires. Chargement réel **non validé**.

Ping UI cluster : `gaia_opal.py` ping `node_pc_ip` / `node_minipc_ip` (défauts `10.0.0.1` / `10.0.0.2`) — en `GAIA_SIM` le ping colonne d’état renvoie faux.

---

## 5. Fichiers env / exemples

| Fichier | Rôle |
|---------|------|
| `gaia.json.example` | Racine courte : `node_pc_ip`, `node_minipc_ip`, Ollama `10.0.0.1:11434`, `server_port` 8001 |
| `config/gaia.json.example` | Schéma large : `peer_port`/`transport_port` 8701, Qdrant off, ntfy `:8080`. **Mixte** : `self_ip=10.0.0.1` mais `node_name=mini-pc` — pas un profil installateur |
| `config/gaia.minipc.json` | Mini-PC cluster : Qdrant **on**, MQTT vers `10.0.0.1`, transport 8701 |
| `config/gaia.example.json` | Variante courte + placeholder OpenRouter |
| `installer/config/gaia.{windows,omarchy,tablet,mobile}.json` | Profils installateur |
| `.env.gaia-real.example` | Backends sense/deploy/fleet + `OLLAMA_HOST` / `QDRANT_URL` / `NATS_URL` |
| `config/.env.gaia-real.minipc.example` | Mini-PC : `GAIA_SELF_IP=10.0.0.2`. **Piège :** `GAIA_TRANSPORT_PORT=8701` est lu par `kernel/transport.py` (UDP) — sourcer ce fichier **remap** le multicast de 15050 vers 8701 |
| `config/gaia.json` (checkout) | Dev local typique `ollama_host=127.0.0.1:11434` — **ne pas** traiter comme le LAN 10.0.0.0/24 |

Copier un exemple vers `{GAIA_BASE}/config/gaia.json`. **Aucun secret** dans git (`openrouter_key` vide).

Variables d’environnement réellement lues (extrait) :

| Variable | Effet |
|----------|--------|
| `GAIA_BASE` | Racine données |
| `GAIA_ALLOW_WEB=1` | Autorise `supervisor.py` |
| `GAIA_STANDALONE=1` | Mesh coupé + Ollama local (`gaia_opal_run.py`) |
| `GAIA_MESH_DISABLED=1` | Positionné par standalone |
| `GAIA_TRANSPORT_PORT` | Port UDP `GaiaTransport` (défaut **15050**). L’exemple Mini-PC le met à **8701** (remap UDP, pas la clé JSON) |
| `GAIA_MESH_PORT` | `edge/node_agent.py` (défaut 15050) |
| `GAIA_NET_BACKEND` / `GAIA_BT_BACKEND` | `windows` / `sim` / `unavailable` — Wi-Fi/BT **locaux** |
| `GAIA_TEST_MODE=1` | Pas de FFI native, pas de scan caméra/USB réel |
| `GAIA_SIM=1` | Backends simulés (tests) |
| `OLLAMA_HOST` / `GAIA_OLLAMA_HOST` | Surcharge hôte Ollama (lanceurs standalone) |
| `QDRANT_URL` | Surcharge client Qdrant si le module la lit |
| `NATS_URL` | `bus/` uniquement |

---

## 6. Windows vs Omarchy (fichiers, pas un LAN mesuré)

| | **Windows (PC-Puissance)** | **Linux / Omarchy (Mini-PC, tablette, clone)** |
|--|---------------------------|-----------------------------------------------|
| Profil cluster | `gaia.windows.json` : nœud canonique `10.0.0.1` | Mini-PC : `gaia.minipc.json` `10.0.0.2` ; Omarchy isolé : `gaia.omarchy.json` **sans IP** |
| UI | `Lancer-GaiaOpal.bat` → PyQt6 | `scripts/launch-gaia-opal.sh` → même `gaia_opal_run.py` |
| Ollama LAN | Pare-feu exemple `scripts/security/configure_ollama_rj45.ps1` (autoriser 10.0.0.2 → 10.0.0.1:11434) — **non exécuté ici** | Client `http://10.0.0.1:11434` si le LLM est sur le PC ; embeddings compose Mini-PC via `host.docker.internal` |
| FFI | `modules/gaia_network.dll` | `modules/libgaia_network.so` |
| Wi-Fi OS | `netsh` (`network_devices.py`) | Pas de netsh ; backend `unavailable` ou SIM en test |
| USB PnP | PowerShell `Get-PnpDevice` | **Skip** hors Windows (`usb_watch._ps_pnp`) |
| Caméras OpenCV | DirectShow | V4L2 |
| Série ESP32 | `COM3` | `/dev/ttyUSB0` (`.env.gaia-real.example`) |
| Données | `%USERPROFILE%\Gaia` (MSI) ou `%CD%` (dev) | `$HOME/Gaia` ou racine du clone (`GAIA_BASE`) |
| rust-core | `--role compute` | `--role rag` + `deploy/mini-pc/gaia-rust.service` (binaire Linux compilé dans cet audit : `rust_core/target/release/gaia-rust-core`) |
| NATS | Exemple `nats://10.0.0.1:4222` (`bus/README.md`) | Même URL ; serveur **non embarqué** |
| Standalone | `Lancer-GaiaOpal-Standalone.bat` | `scripts/launch-gaia-opal-standalone.sh` |

---

## 7. Routes HTTP rust-core (source, non exécutées ici)

Défaut bind `0.0.0.0:8080` (`rust_core/src/cli.rs` + `main.rs`) :

| Endpoint | Auth middleware |
|----------|-----------------|
| `GET /health` | public |
| `GET /mesh/devices` | public |
| `POST /mesh/ping` | protégé (sauf chemins listés public) |
| `POST /vector/search`, `POST /vector/index` | JWT |
| `POST /security/token` | public |
| `GET/POST /persistence/get|set` | JWT |
| `GET /ws` | stub (JSON « disponible », pas un vrai upgrade validé ici) |

`cd rust_core && cargo test` : **52 passed** (2026-09-11). Premier run **en ligne** (crates.io) ; ensuite `cargo test --offline` OK. Les routes ci-dessus sont celles du **code** ; le serveur HTTP n’a pas été laissé en écoute dans cet audit (`--show-config` seulement).
