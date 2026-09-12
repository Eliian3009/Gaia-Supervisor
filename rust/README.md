# Workspace Rust Gaia (`rust/`)

Crates listés dans `Cargo.toml`. L’UI canonique reste **Ga-iA-Opal** (PyQt) : ces crates
fournissent des bibliothèques natives (cdylib) appelées via `modules/gaia_ffi.py`.

## Build

```bash
cd rust
cargo build
cargo test
```

## Rebuild des DLL / .so pour Opal

Depuis la racine du dépôt :

```bash
python scripts/build_dll.py
```

### Windows (PC-Puissance)

1. Installer [Rust](https://rustup.rs/) (toolchain stable) et **MSVC Build Tools**.
2. À la racine du dépôt :

```bat
python scripts\build_dll.py
```

Équivalent manuel :

```bat
cd rust
cargo build --release -p gaia-network -p gaia-create -p gaia-system -p gaia-knowledge
copy /Y target\release\gaia_network.dll ..\modules\gaia_network.dll
copy /Y target\release\gaia_create.dll ..\modules\gaia_create.dll
copy /Y target\release\gaia_system.dll ..\modules\gaia_system.dll
copy /Y target\release\gaia_knowledge.dll ..\modules\gaia_knowledge.dll
```

3. Relancer Opal (`Lancer-GaiaOpal.bat` / `python gaia_opal.py`).
4. Contrôle : `python -c "from modules.gaia_ffi import dll_info; print(dll_info())"`

`GAIA_TEST_MODE=1` désactive tout chargement natif (pytest).

## FFI exposé

| Crate | Symboles C | Fallback Python |
|-------|------------|-----------------|
| `gaia-network` | `wifi_*_ffi`, `bt_*_ffi`, `usb_scan_ffi` | `modules/network_devices.py`, `bluetooth_devices.py` |
| `gaia-create` | `create_probe_comfyui_ffi`, `create_generate_image_ffi`, `create_dream_seed_ffi` | `modules/comfyui_client.py` + graine locale |
| `gaia-system` | `system_telemetry_ffi`, `system_snapshot_ffi`, `system_diagnostic_ffi` | `core/observability.py` |
| `gaia-knowledge` | `knowledge_search_path_ffi` | `core/knowledge.search_all` |

`gaia-desktop` (Tauri) reste un assemblage optionnel — **pas** le shell Opal.
`gaia-chat` / `gaia-trust` / `gaia-audit` / `gaia-productivity` sont des libs Rust
utilisées par desktop ; elles ne sont pas encore des cdylib Opal.

## Benchmarks (offline-safe)

Tableau comparatif Python vs Rust : [`docs/BENCHMARKS-FFI.md`](../docs/BENCHMARKS-FFI.md).

```bash
cargo bench -p gaia-network --bench network_hot_path
cargo bench -p gaia-create --bench create_hot_path
cargo bench -p gaia-system --bench system_hot_path
cargo bench -p gaia-knowledge --bench knowledge_hot_path

cargo run -p gaia-network --example bench_network --release
cargo run -p gaia-create --example bench_create --release
cargo run -p gaia-system --example bench_system --release

# Depuis la racine du dépôt (JSON dans output/benchmarks/, gitignoré)
PYTHONPATH=. python scripts/bench_baseline.py --backend both
```

Windows : le même script écrit `output/benchmarks/baseline_python_ffi.json`.
