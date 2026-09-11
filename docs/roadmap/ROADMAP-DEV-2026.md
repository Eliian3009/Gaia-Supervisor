# Plan de développement Gaia-Opal — septembre 2026

**Fichier actif** (plan produit). Ne pas confondre avec l’index historique 100 volumes (`docs/roadmap/README.md`).  
**Hors scope long terme :** [`docs/ROADMAP-DEFERREES.md`](../ROADMAP-DEFERREES.md) (LoRA, AR/VR, ComfyUI/FLUX, Quest, etc.).  
**Ne pas merger cette branche dans `main`** tant que l’utilisateur n’a pas fusionné manuellement la PR #52.

| | Valeur |
|---|---|
| **Date** | 11 septembre 2026 |
| **Dépôt** | [Eliian3009/Gaia-Supervisor](https://github.com/Eliian3009/Gaia-Supervisor) |
| **Branche de travail** | `cursor/audit-sante-projet-3785` (PR #52) — **pas** `main` |
| **Version fichier** | `VERSION` = `1.0_Final` |
| **Licence** | MIT |

---

## État actuel (mesuré, audit cloud Linux 2026-09-11)

Chiffres lus dans `TEST_LOG.md` / `ETAT-PROJET.md` — pas un LAN pingé, pas une UI Windows lancée ici.

| Mesure | Résultat | Commande |
|--------|----------|----------|
| Pytest CI-like | **877** passed, 14 skipped, 37 deselected, 1 xfailed, 1 xpassed | `pytest tests/ -q -m "not slow and not network" --timeout=25 --timeout-method=thread` |
| `rust_core` | **52** passed | `cd rust_core && cargo test` |
| `gaia-network` | **46** passed | `cd rust && cargo test -p gaia-network` |
| Surfaces produit | **6** (4 UI/runtime + 2 canaux chat) | README / `ETAT-PROJET.md` |
| Apps PyQt6 | **34** `AppSpec` | `apps/registry.py` |
| FFI Linux | `modules/libgaia_network.so` recompilé (x86_64) | `cargo build -p gaia-network --release` |
| FFI Windows | `modules/gaia_network.dll` versionnée, **non** reconstruite dans l’audit cloud | à faire sur PC-Puissance |
| Mesh RJ45 10.0.0.1 ↔ 10.0.0.2 | **Non mesuré** | câble / ping / rust-core en écoute absents ici |
| Qdrant Mini-PC | Clé `qdrant_enabled: true` dans `config/gaia.minipc.json` seulement ; `DEFAULTS` = off | compose **non joué** |

**Stack (choix figé) :**

- **Python** = UI PyQt6, 34 apps, glue RAG, kernel EventBus, `GaiaTransport` UDP, scripts.
- **Rust** = HTTP (`gaia-rust-core` `:8080`), FFI (`gaia-network` dll/.so), hot paths mesh/vecteur.

**Ports (ne pas les confondre) :**

| Port | Rôle | Source |
|------|------|--------|
| **15050** UDP | Bind multicast `GaiaTransport` (`224.0.0.150`) | `kernel/transport.py` |
| **8701** | Clés JSON `transport_port` / `peer_port` (audit) — **pas** le bind UDP | `config/gaia.minipc.json` |
| **8080** | HTTP `gaia-rust-core` | `rust_core/src/cli.rs` |
| **2586** | ntfy auto-hébergé (défaut `ntfy_base`) — **pas** rust-core `:8080` | `core/gaia_common.py` `DEFAULTS` |
| **8001** | Web chat-first opt-in, bind loopback | `GAIA_ALLOW_WEB=1` |

---

## Les 6 surfaces (phase 2 — cible produit)

Ne pas élargir iPhone / WhatsApp / web au-delà du **chat**. Les 34 apps restent sur Windows (et l’UI Omarchy native si on l’y porte), pas sur le téléphone ni WhatsApp.

| # | Surface | Contenu | Stack / entrée |
|---|---------|---------|----------------|
| 1 | **Windows UI** | Bureau Gaia-Opal, **34 apps** PyQt6 | `Lancer-GaiaOpal.bat` → `gaia_opal_run.py` |
| 2 | **Runtime dual-OS** | Kernel, transport, services Windows **et** Linux | Python glue ; Rust HTTP/FFI |
| 3 | **UI Omarchy native** | Mini-PC / tablette — lanceurs Linux, pas un port des `.bat` | `scripts/launch-gaia-opal.sh` + `config/gaia.minipc.json` / `gaia.omarchy.json` |
| 4 | **Web chat** | Navigateur, **chat-first**, Trust=0, bind **local** | `GAIA_ALLOW_WEB=1` → `core/web_chat.py` (`127.0.0.1:8001`). `supervisor.py` = legacy (`GAIA_WEB_LEGACY=1`) |
| 5 | **iPhone** | **Chat only** — pas les 34 apps | `installer/config/gaia.mobile.json` `surface: chat` |
| 6 | **WhatsApp** | **Chat only** — pas les 34 apps | `modules/whatsapp_chat.py` (contrat ; pas d’envoi réel sans config) |

---

## Phase 0 — Verrouiller

**But :** figer un checkout utilisable sur le matériel réel. **Merge `main` : manuel, par l’utilisateur** (PR #52). Cette branche ne merge pas.

| # | Action | Qui | Preuve |
|---|--------|-----|--------|
| 0.1 | Merger la PR #52 dans `main` **si** revue OK | Utilisateur | GitHub merge (pas l’agent) |
| 0.2 | `git pull` sur PC-Puissance (Windows) et Mini-PC (Omarchy) | Utilisateur | `git log -1` identique |
| 0.3 | Rebuild `gaia_network.dll` Windows (voir `docs/BUILD-AND-INSTALL.md`) | Utilisateur Windows | DLL datée, `scripts/build_dll.py` exit 0 |
| 0.4 | Smoke Windows : `Lancer-GaiaOpal.bat` / `gaia_opal_run.py` | Utilisateur | Fenêtre PyQt6, 34 apps visibles |
| 0.5 | Smoke Omarchy : `scripts/launch-gaia-opal.sh` + profil `gaia.minipc.json` | Utilisateur Mini-PC | UI native Linux, pas de `DISPLAY=` forcé |

**Done when :** les deux machines tournent le même SHA ; smoke UI Windows **et** Omarchy décrits (notes utilisateur) ; DLL Windows reconstruite **ou** explicitement reportée comme encore ancienne.

---

## Phase 1 — Runtime dual-OS

**But :** le runtime (surface 2) est réel sur le RJ45, pas seulement dans les JSON.

| # | Action | Détail |
|---|--------|--------|
| 1.1 | rust-core Mini-PC `:8080` | `gaia-rust-core --role rag` (ou équivalent systemd `deploy/mini-pc/`) ; `curl http://10.0.0.2:8080/health` |
| 1.2 | Mesh RJ45 10.0.0.1 ↔ 10.0.0.2 **mesuré** | ping + `POST /mesh/ping` ; latence notée (pas un claim « &lt;1 ms » sans mesure) |
| 1.3 | Ports 15050 vs 8701 | UDP kernel reste **15050** ; JSON audit **8701** ; ne pas sourcer `GAIA_TRANSPORT_PORT=8701` sans savoir que ça remap l’UDP |
| 1.4 | ntfy vs rust-core `:8080` | Défaut ntfy = **`:2586`** ; rust-core garde **`:8080`** |
| 1.5 | Qdrant Mini-PC | `qdrant_enabled` déjà true dans `gaia.minipc.json` ; compose/écoute `:6333` à valider sur machine |
| 1.6 | FFI dll + so | `.so` Linux CI/cloud ; `.dll` Windows phase 0.3 |

**Done when :** `curl` health rust-core depuis les deux nœuds ; ping RJ45 journalisé ; aucun service Gaia n’écoute ntfy sur `:8080` ; Qdrant Mini-PC `GET /readyz` ou équivalent OK **ou** ticket d’échec factuel.

---

## Phase 2 — 6 surfaces

**But :** chaque surface a un chemin documenté et un test de contrat. Chat-only reste chat-only.

| Surface | Livrable phase 2 | Hors phase 2 |
|---------|------------------|--------------|
| 1 Windows UI | Smoke 34 apps (phase 0) ; pas de régression pytest GUI | Refonte visuelle |
| 2 Runtime dual-OS | Phase 1 livrée | Flotte tablette prod (phase 4) |
| 3 UI Omarchy native | Lanceur + `gaia.minipc.json` smoke | Parité pixel-perfect Windows |
| 4 Web chat | `core/web_chat.py` chat-first, Trust=0, loopback | Réactiver tout `supervisor.py` (caméra, tools) comme surface mobile |
| 5 iPhone | Profil `surface: chat` ; pas les 34 apps | App Store / suite d’apps |
| 6 WhatsApp | Module contrat chat-only ; pas d’envoi sans config ; pas de credentials git | Cloud API live, broadcast, bots métier |

**Done when :** tests `test_product_surfaces.py`, `test_web_chat.py`, `test_whatsapp_chat.py` verts ; README liste les 6 surfaces sans promettre les 34 apps sur iPhone/WhatsApp ; `GAIA_ALLOW_WEB=1` ouvre une **page chat** utilisable en local.

---

## Phase 3 — Voix, SSH, RAG, notifs, kanban/agenda

Modules déjà ébauchés dans le dépôt (`modules/voice_engine.py`, RAG/Qdrant, `gaia_notify`, apps kanban/agenda). Cette phase = **bout-en-bout sur matériel**, pas une réécriture roadmap modules fantômes.

| # | Chantier | Critère |
|---|----------|---------|
| 3.1 | Voix | TTS/STT local depuis l’UI Windows (et Omarchy si micro présent) |
| 3.2 | SSH PC → Mini | Session depuis Gaia-Opal vers Mini-PC (clefs, pas mot de passe git) |
| 3.3 | RAG bout-en-bout | Index local + Qdrant Mini-PC + requête UI avec citation |
| 3.4 | Notifs | ntfy `:2586` (ou ntfy.sh si online) ; pas de collision `:8080` |
| 3.5 | Kanban / agenda | Apps existantes : persistance + rappel ; pas un nouveau framework |

**Done when :** un parcours utilisateur documenté pour chacun des 5 items (commande + résultat observé), sans élargir iPhone/WhatsApp au-delà du chat.

---

## Phase 4 — Flotte prod

| # | Chantier | Note |
|---|----------|------|
| 4.1 | Tablette Omarchy | Client (`gaia.tablet.json`) — pas l’iPhone |
| 4.2 | Sync fichiers/état | Entre PC et Mini ; conflits explicites |
| 4.3 | Metrics | Observabilité déjà partielle (`core/observability.py`) — exposer ce qui est mesuré |
| 4.4 | Firewall / mTLS | `docs/PLAN-FIREWALL.md` est historique (UI `:8080` faux) — réécrire règles sur rust-core 8080 + UDP 15050 + ntfy 2586 |
| 4.5 | Guides | GETTING-STARTED + deploy/* alignés sur ce plan |

**Done when :** tablette client documentée ; sync a un contrat `{"ok": bool}` ; guide firewall ne dit plus « Gaia-Opal UI `:8080` ».

---

## Hors scope

Tout ce qui est dans [`docs/ROADMAP-DEFERREES.md`](../ROADMAP-DEFERREES.md) : LoRA/unsloth, AR/VR Quest, ComfyUI/FLUX, ControlNet, vidéo générative, photogrammétrie, drone/LiDAR, MusicGen, marketplace presets réseau.

Aussi hors de ce plan : merger automatique vers `main`, exposition publique du web (`0.0.0.0`), credentials WhatsApp dans git, suite d’apps sur iPhone.

L’index **100 volumes** (`volet-01` … `volet-10`) reste **historique** — on ne le réécrit pas pour coller à ce plan.

---

## Critères « Done when » (plan entier, horizon produit)

- [ ] PR #52 mergée **par l’utilisateur** (ou décision explicite de rester sur cette branche)
- [ ] Checkouts Windows + Omarchy au même SHA
- [ ] `gaia_network.dll` Windows rebuild + `libgaia_network.so` Linux
- [ ] Smoke `gaia_opal_run` Windows et `launch-gaia-opal.sh` + `gaia.minipc.json`
- [ ] rust-core Mini-PC `:8080` health OK ; mesh RJ45 mesuré
- [ ] ntfy **≠** `:8080` (défaut `:2586`)
- [ ] 6 surfaces documentées ; web = chat-first Trust=0 loopback ; WhatsApp = contrat chat-only
- [ ] Voix, SSH PC→Mini, RAG e2e, notifs, kanban/agenda : un parcours chacun
- [ ] Flotte : tablette, sync, metrics, firewall corrigé, guides
- [ ] Pytest CI-like verte (ordre de grandeur : 877+ ; ne pas régresser)

---

## Prochaines 5 actions (ordre)

1. **Utilisateur :** reviewer / merger PR #52 (manuel) — l’agent ne merge pas `main`.
2. **Windows :** rebuild `gaia_network.dll` (`python scripts/build_dll.py` ou cargo, voir BUILD-AND-INSTALL) + smoke `Lancer-GaiaOpal.bat`.
3. **Mini-PC :** `git pull` + `./scripts/launch-gaia-opal.sh` avec `config/gaia.minipc.json` + lancer `gaia-rust-core --port 8080`.
4. **Mesurer** ping/mesh `10.0.0.1` ↔ `10.0.0.2` et noter le RTT (phase 1.2).
5. **Continuer le code sur cette branche :** web chat-first, contrat WhatsApp, garder pytest verte (chantier B de la PR).

---

*Plan produit Gaia-Opal · septembre 2026 · 6 surfaces · Python=UI/apps/RAG glue · Rust=HTTP/FFI/hot paths · Trust=0*
