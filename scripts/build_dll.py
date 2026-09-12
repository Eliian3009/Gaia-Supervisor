#!/usr/bin/env python3
"""Compile les cdylib Rust (DLL Windows / .so Linux) et les copie dans modules/.

Crates FFI :
  - gaia-network   → gaia_network.dll / libgaia_network.so
  - gaia-create    → gaia_create.dll / libgaia_create.so
  - gaia-system    → gaia_system.dll / libgaia_system.so
  - gaia-knowledge → gaia_knowledge.dll / libgaia_knowledge.so

Usage :
  python scripts/build_dll.py              # tous les crates
  python scripts/build_dll.py gaia-network # un seul crate
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

FFI_CRATES = ("gaia-network", "gaia-create", "gaia-system", "gaia-knowledge")


def native_artifact_name(platform: str | None = None, crate: str = "gaia-network") -> str:
    """Nom du fichier produit par cargo cdylib selon l'OS."""
    plat = sys.platform if platform is None else platform
    stem = crate.replace("-", "_")
    if plat == "win32":
        return f"{stem}.dll"
    if plat == "darwin":
        return f"lib{stem}.dylib"
    return f"lib{stem}.so"


def _build_one(rust_dir: Path, output_dir: Path, crate: str) -> Path:
    lib_name = native_artifact_name(crate=crate)
    print(f"[build_dll] Building {crate} in {rust_dir} → {lib_name}...")

    result = subprocess.run(
        ["cargo", "build", "--release", "-p", crate],
        cwd=str(rust_dir),
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"[build_dll] Build FAILED ({crate}):")
        print(result.stderr)
        sys.exit(1)

    target_dir = rust_dir / "target" / "release"
    alts = [lib_name]
    if lib_name.endswith(".so"):
        alts.append(f"{crate.replace('-', '_')}.so")
    elif lib_name.endswith(".dll"):
        alts.append(f"{crate.replace('-', '_')}.dll")

    dll_path = None
    for alt in alts:
        candidate = target_dir / alt
        if candidate.exists():
            dll_path = candidate
            break
    if dll_path is None:
        print(f"[build_dll] artefact introuvable dans {target_dir} ({lib_name})")
        print(
            f"[build_dll] Contents: {list(target_dir.iterdir()) if target_dir.is_dir() else '(absent)'}"
        )
        sys.exit(1)

    output_dir.mkdir(parents=True, exist_ok=True)
    dest = output_dir / lib_name
    shutil.copy2(str(dll_path), str(dest))
    size_mb = dest.stat().st_size / (1024 * 1024)
    print(f"[build_dll] OK {dest} ({size_mb:.1f} MB)")
    return dest


def main() -> None:
    root = Path(__file__).parent.parent
    rust_dir = root / "rust"
    output_dir = root / "modules"
    requested = [a for a in sys.argv[1:] if not a.startswith("-")]
    crates = tuple(requested) if requested else FFI_CRATES
    for crate in crates:
        if crate not in FFI_CRATES:
            print(f"[build_dll] crate inconnu : {crate} (attendus : {', '.join(FFI_CRATES)})")
            sys.exit(1)
        _build_one(rust_dir, output_dir, crate)


if __name__ == "__main__":
    main()
