# État du projet — Gaia-Supervisor / Gaia-Opal

Source de vérité **version** : fichier `VERSION` (`1.0_Final`).  
Un libellé « v11.0.0 » subsiste dans `docs/RELEASE.md` et d’anciens HTML — **pas** la valeur `VERSION`.

Dernière vérif chiffrée : `TEST_LOG.md` (2026-09-11).

## Produit

Compagnon IA local **offline-first** (PyQt6 + Ollama), Trust=0.  
Audience : usage familial / bureau. **Même dépôt** pour **Windows** (PC-Puissance) et **Linux / Omarchy** (Mini-PC, tablette).

## Architecture (lue dans le code)

1. `gaia_opal_run.py` → `os.py native` → `gaia_opal.py` (`GaiaOpalWindow`) → `apps/registry.py` (**34 apps**)
2. Kernel `kernel/` + `ToolRegistry` (`call_tool`)
3. Web `supervisor.py` **opt-in** `GAIA_ALLOW_WEB=1` (`127.0.0.1:8001`)
4. Bridge Rust optionnel `modules/gaia_ffi.py` — **non chargé** si `GAIA_TEST_MODE=1`
5. Plan mesh (config) : `gaia_common.cfg` nœuds `pc-puissance` / `mini-pc`, gateway `10.0.0.1`, `link_policy: rj45_only`

## Réseau (fichiers, non validé comme LAN réel)

Voir README section « Réseau et communication ». IPs d’exemple `10.0.0.1` / `.2` / `.10` / `.11` dans `gaia.json.example` et `deploy/`. Qdrant et MQTT **off** par défaut. NATS documenté dans `bus/` — client Python non dans `requirements.txt` actif.

## Comment lancer / tester (commandes réellement exécutées sur Linux)

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt pytest pytest-qt pytest-timeout
QT_QPA_PLATFORM=offscreen .venv/bin/python -m tests.test_imports
QT_QPA_PLATFORM=offscreen GAIA_SIM=1 GAIA_TEST_MODE=1 \
  .venv/bin/python -m pytest tests/ -q --tb=line -m "not slow and not network" --timeout=25
python os.py native    # boot kernel observé ; UI interactive non validée
python os.py audit     # 17 failures structurelles (exit 1)
```

Windows (présents, **non exécutés** dans l’audit cloud) : `Install-Gaia.bat`, `Lancer-GaiaOpal.bat`.

Build EXE prévu : `pyinstaller build_opal.spec` → nom `Gaia-Opal-1.0_Final` (**non exécuté** ici).

## Santé (validé vs non validé)

### Validé (Linux cloud, 2026-09-11)

- Smoke imports 4/4 (cadquery SKIP)
- `compileall` des paquets principaux
- Pytest CI-like : **817 passed** / 24 failed / 15 skipped / 37 deselected
- Boot `os.py native` jusqu’à `state=running` (7 services)
- Classe `GaiaOpalWindow` importable

### Cassé / encore rouge (24 tests)

- GUI expert : `agent_rail` / `module_bar` absents de `GaiaExpertShell`
- Skins : icônes `chat-first` manquantes ; timeouts stylesheet
- Plugins : pas de `plugins/meteo_plugin.py` ; `plugins_dir introuvable`
- `security_audit` : API actuelle (`run_audit`) ≠ tests V157
- Transport presets : `GaiaTransport(..., node_name=)` n’existe pas
- Qdrant défaut `enabled=False` (`test_v2_skeleton`)
- Gaialyzer : 17 failures naming skills

### Non testé / non validé

- UI manuelle, chat Ollama, RAG live, pentest réel, mesh RJ45, tablette, iPhone
- PyInstaller
- `cargo test` Rust (crates absents offline)
- DLL/SO `gaia_network` présentes dans `modules/` ; chargement FFI non validé ici
- Serveur web `GAIA_ALLOW_WEB=1`
- Lanceurs `.bat` Windows (créés/alignés, pas joués ici)

## Docs

README racine aligné sur le code (2026-09-11). Absents : `README.en.md`, `CHANGELOG.md`, `LANCER.md`.  
PNG de validation : 34 apps + 2 extras dans `docs/validation/screenshots/`. DLL/SO `gaia_network` présentes (`modules/`).
