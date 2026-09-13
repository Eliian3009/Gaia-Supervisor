# Bridge réseau `gaia_network` (FFI)

État au 2026-09-11 — Ga-iA-Opal-V0.1.

## Bibliothèques versionnées

| Fichier | Plateforme | Rôle |
|---------|------------|------|
| `modules/libgaia_network.so` | Linux x86_64 | FFI Wi-Fi / Bluetooth / USB |
| `modules/gaia_network.dll` | Windows | même ABI (rebuild sur PC-Puissance) |
| `modules/libgaia_network.dylib` | macOS | nom prévu, **non versionné** ici |

Source Rust : `rust/crates/gaia-network` (`wifi_scan_ffi`, `bt_scan_ffi`, `usb_scan_ffi`, …).

## Chargement Python

1. `modules/gaia_ffi.py` cherche la bibliothèque native, configure ctypes, parse le JSON.
2. `modules/gaia_rust_bridge.py` expose la même API que les modules Python historiques.
3. `modules/network_control.py` **essaie le FFI d’abord**, puis retombe sur :
   - Windows : `netsh` / PowerShell (sortie FR et EN : Authentification, Canal, État)
   - Linux : `nmcli`, puis `iw`, `bluetoothctl`, `lsusb`

`GAIA_TEST_MODE=1` **n’charge jamais** le binaire natif (évite les segfaults en CI).

## Scan live FR

`wifi_scan_live()` retourne `{ok, backend, reseaux, source}` avec libellés
`authentification` et `canal` en plus des clés historiques (`auth`, `channel`).

Backends possibles : `rust` | `netsh` | `nmcli` | `iw` | `os`.

## Rebuild

```bash
cargo build -p gaia-network --release
# Linux : copier target/release/libgaia_network.so → modules/
# Windows : scripts/build_dll.py (PC-Puissance)
```
