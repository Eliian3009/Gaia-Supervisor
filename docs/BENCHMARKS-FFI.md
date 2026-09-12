# Benchmarks FFI — Python vs Rust (offline-safe)

Mesures **lecture seule** : scan Wi-Fi local, stub création (`dream_seed`), probe ComfyUI,
télémétrie. Aucun pentest, brute-force, ni génération d’image.

`face_detect` n’est **pas** dans cette passe (vision Python YuNet/Haar inchangée).

## Comment rejouer

```bash
# Criterion (hot path Rust)
cd rust
cargo bench -p gaia-network --bench network_hot_path
cargo bench -p gaia-create --bench create_hot_path
cargo bench -p gaia-system --bench system_hot_path
cargo bench -p gaia-knowledge --bench knowledge_hot_path

# Rapport texte (cold / steady / débit)
cargo run -p gaia-network --example bench_network --release
cargo run -p gaia-create --example bench_create --release
cargo run -p gaia-system --example bench_system --release

# Baseline ctypes / Python (écrit output/benchmarks/*.json, gitignoré)
PYTHONPATH=. python scripts/bench_baseline.py --backend both
```

Sur Windows (PC-Puissance), le même script produit
`output/benchmarks/baseline_python_ffi.json` pour caler la colonne Python machine.

## Tableau comparatif (Linux cloud, 2026-09-12)

Host `cursor`, x86_64, `scripts/bench_baseline.py --backend both --warmup 2 --iters 15`.
Python = fallback Opal (`network_devices` SIM sur Linux + socket probe 8188).
Rust = cdylib via `modules/gaia_ffi.py` (scan `nmcli`/`iwlist` réel ou échec rapide).

| Catégorie | Backend | Cold start (ms) | Steady-state médiane (ms) | Débit (ops/s) | Notes |
|-----------|---------|----------------:|--------------------------:|--------------:|-------|
| `network_scan` | Python | 98.74 | 0.002 | 440 723 | Import + SIM Linux (`_sim_wifi_networks`) |
| `network_scan` | Rust | 1.98 | 0.16 | 5 684 | Scan local réel / échec rapide |
| `network_status` | Python | 0.004 | 0.002 | 504 966 | SIM |
| `network_status` | Rust | 0.08 | 0.06 | 17 250 | `wifi_status` natif |
| `create_stub` (`dream_seed`) | Python | 4.02 | 0.002 | 436 097 | Fallback déterministe |
| `create_stub` (`dream_seed`) | Rust | 0.72 | 0.01 | 164 781 | `create_dream_seed_ffi` |
| `create_status` (probe 8188) | Python | 0.14 | 0.02 | 44 943 | `socket.connect` 50 ms timeout |
| `create_status` (probe 8188) | Rust | 0.80 | 0.06 | 17 449 | `probe_comfyui` (NON DISPONIBLE) |
| `system_telemetry` | Python | 117.89 | 0.25 | 4 042 | `observability.snapshot` (cold = import) |
| `system_telemetry` | Rust | 9.46 | 1.53 | 659 | `sysinfo` (plus de métriques CPU/RAM) |
| `face_detect` | — | — | — | — | Pas dans cette passe |

### Hot path Rust (`cargo run --example`, release)

| Fonction | Cold (ms) | Steady (ms) | ops/s |
|----------|----------:|------------:|------:|
| `network_evaluate_health` | 0.009 | ~0 | 3.1e6 |
| `create_dream_seed` | 0.005 | ~0 | 3.1e6 |
| `system_telemetry` (sysinfo) | 1.81 | 1.47 | 677 |
| `system_telemetry_json` | 0.011 | 0.001 | 7.7e5 |

Criterion (`create_hot_path --quick`) : `dream_seed` ≈ **254 ns**, `dream_seed_json` ≈ **1.13 µs**.

## Lecture

- Le **cold start Python** est dominé par les imports (`network_scan` / `system_telemetry` ~100 ms).
- Le **scan Rust** n’est pas comparable au SIM Python : il interroge la stack Wi-Fi locale.
- `create_status` est un **stub de disponibilité**, pas une génération d’image.
- Windows : coller les chiffres de `output/benchmarks/baseline_python_ffi.json` dans une colonne « PC-Puissance » quand le script y aura tourné.
