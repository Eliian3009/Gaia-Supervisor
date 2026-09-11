# État du projet — Gaia-Supervisor / Gaia-Opal

Source de vérité **version** : fichier `VERSION` (`1.0_Final`).  
Un libellé « v11.0.0 » subsiste dans `docs/RELEASE.md` et d’anciens HTML — **pas** la valeur `VERSION`.

Dernière vérif chiffrée : `TEST_LOG.md` (2026-09-11 22:26 UTC, UI unique Ga-iA-Opal-V0.1).

## Produit

Compagnon IA local **offline-first** (PyQt6 + Ollama), Trust=0.  
Audience : usage familial / bureau.

## Surfaces cibles (Julien)

| # | Surface | Contenu | Stack |
|---|---------|---------|-------|
| 1 | UI Windows Gaia-Opal | Bureau, 34 apps | **Python / PyQt6** |
| 2 | Runtime Windows+Linux | Kernel, transport, services | Python glue ; **Rust** HTTP/mesh/FFI (`rust_core`, `gaia-network`) |
| 3 | UI Linux Omarchy | Mini-PC / tablette — lanceurs Linux, pas un port `.bat` | `launch-gaia-opal.sh`, configs `minipc` / `omarchy` / `gaia_tablet.py` |
| 4 | iPhone | **Chat seulement** — pas les 34 apps | `gaia.mobile.json` `surface: chat` |
| 5 | Page web navigateur | Opt-in Trust=0 **chat-first**, `127.0.0.1:8001` | `core/web_chat.py` + `GAIA_ALLOW_WEB=1` (`supervisor.py` legacy) |
| 6 | WhatsApp | Canal **chat seulement** | `modules/whatsapp_chat.py` (pas d’envoi sans config / `GAIA_WHATSAPP_SEND`) |

Ne pas élargir iPhone / WhatsApp / web-chat au-delà du chat **sauf** ce qui existe déjà (`supervisor.py` legacy a d’autres routes : ne pas en ajouter pour le mobile).

## Architecture (lue dans le code)

1. `gaia_opal_run.py` → `core/opal_boot.py` → `os.py native` (`GAIA_LAUNCHER_OWNS_UI=1`) → `gaia_opal.py` (**Ga-iA-Opal-V0.1** `GaiaOpalWindow`, sidebar Accueil/Chat/Réseau/…). `apps/registry.py` (**34 apps**) reste le catalogue modules, plus le chrome NavTwoTier. Même `sys.executable` venv. `python os.py native` seul lance l’UI.
2. Kernel `kernel/` + `ToolRegistry` (`call_tool`)
3. Web `core.web_chat` **opt-in** `GAIA_ALLOW_WEB=1` (`127.0.0.1:8001`)
4. Bridge Rust optionnel `modules/gaia_ffi.py` — **non chargé** si `GAIA_TEST_MODE=1`
5. Plan mesh (config) : `gaia_common.cfg` nœuds `pc-puissance` / `mini-pc`, gateway `10.0.0.1`, `link_policy: rj45_only`

## Réseau (fichiers, non validé comme LAN réel)

Voir README section « Réseau et communication ». IPs d’exemple `10.0.0.1` / `.2` / `.10` / `.11` dans `gaia.json.example` et `deploy/`. Qdrant et MQTT **off** par défaut. NATS documenté dans `bus/` — client Python non dans `requirements.txt` actif.

**Ports (ne pas les confondre) :**

| Port | Rôle | Source |
|------|------|--------|
| **15050** UDP | Bind multicast `GaiaTransport` (`224.0.0.150`) | `kernel/transport.py` `GAIA_TRANSPORT_PORT` |
| **8701** | Clé JSON `transport_port` / `peer_port` (audit/presets) — **pas** le bind UDP | `config/gaia.minipc.json` |
| **8080** | Serveur HTTP `gaia-rust-core` | `rust_core/src/cli.rs` |
| **8001** | Web chat-first `core.web_chat` | `GAIA_ALLOW_WEB=1` (`supervisor.py` si `GAIA_WEB_LEGACY=1`) |

## Comment lancer / tester (commandes réellement exécutées sur Linux)

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt pytest pytest-qt pytest-timeout
QT_QPA_PLATFORM=offscreen .venv/bin/python -m tests.test_imports
QT_QPA_PLATFORM=offscreen GAIA_SIM=1 GAIA_TEST_MODE=1 \
  .venv/bin/python -m pytest tests/ -q --tb=line \
  -m "not slow and not network" --timeout=25 --timeout-method=thread
python os.py audit     # 0 failure naming (WARN liens MD / vocab boot)
cd rust_core && cargo test          # réseau la 1re fois (crates.io)
cd rust_core && cargo test --offline  # OK une fois le cache rempli
cd rust && cargo test -p gaia-network
```

`--timeout-method=thread` est **nécessaire** : le timeout `signal` ne tue pas les hangs Qt.

Windows (présents, **non exécutés** dans l’audit cloud) : `Install-Gaia.bat`, `Lancer-GaiaOpal.bat`.

Build EXE prévu : `pyinstaller build_opal.spec` → nom `Gaia-Opal-1.0_Final` (**non exécuté** ici).

## Santé (validé vs non validé)

### Validé (Linux cloud, 2026-09-11 17:18 UTC)

- Smoke imports **4/4** (cadquery SKIP)
- Pytest CI-like : **923 passed**, 14 skipped, 37 deselected, 1 xfailed, 1 xpassed, 7 warnings in 151.18s ; **exit 0** (PR cohérence boot, 2026-09-11 18:31)
- `os.py audit` : **0 failure** (WARN dangling-ref / vocab-uncovered / 1 lecture non-UTF-8)
- `GaiaTransport(node_name=…, peer_port=8701)` : bind UDP **15050** inchangé
- `plugins/meteo_plugin.py` découvert ; `plugins_dir` = dépôt `plugins/`
- `cd rust_core && cargo test` : **52 passed** (reqwest/tungstenite **rustls**, plus d’openssl-sys)
- `cd rust_core && cargo test --offline` : **52 passed** après `cargo fetch` / 1er run en ligne
- `cd rust && cargo test -p gaia-network` : **46 passed** (`cdylib` + `rlib`)
- Binaire `rust_core/target/release/gaia-rust-core --show-config` → bind `0.0.0.0:8080`
- `libgaia_network.so` recompilé (Linux x86_64) dans `modules/` ; DLL Windows **non** reconstruite ici

### Cassé / encore rouge

- *(pytest CI-like : 0 failed)*
- Audit : WARN liens markdown/wikilink (docs/exemples, pas des failures)
- `test_v145_observability.py::test_peer_up_transport_reel` marqué **slow** (hors CI-like) — sonde heartbeat, pas le bind 15050
- PyInstaller / UI manuelle / LAN RJ45 non exercés

### Non testé / non validé

- UI manuelle, chat Ollama, RAG live, pentest réel, mesh RJ45, tablette, iPhone
- PyInstaller
- Chargement FFI réel hors `GAIA_TEST_MODE=1`
- Serveur web `GAIA_ALLOW_WEB=1` et HTTP rust-core **en écoute** (seul `--show-config` joué)
- Lanceurs `.bat` Windows (créés/alignés, pas joués ici)
- `gaia_network.dll` (Windows) — binaire Linux seulement recompilé

## Rust vs Python (choix)

**Compilé / tests verts (gain réel) :**

- `rust_core` — serveur HTTP Axum, mesh discovery, JWT, cache vecteur, persistance sled
- `rust/crates/gaia-network` — FFI Wi-Fi/BT/USB + diagnostics (`libgaia_network.so`)

**Reste Python (volontaire) :** UI PyQt6, `apps/registry.py`, orchestration, RAG glue, scripts, kernel EventBus, `GaiaTransport` UDP (API Python alignée sur le mesh 224.0.0.150:15050).

## Docs

README racine aligné sur le code (2026-09-11). Absents : `README.en.md`, `CHANGELOG.md`, `LANCER.md`.  
PNG de validation : 34 apps + 2 extras dans `docs/validation/screenshots/`.
