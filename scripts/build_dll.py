#!/usr/bin/env python3
"""Compile la bibliothèque native gaia_network (DLL Windows / .so Linux) et la copie dans modules/."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path


def native_artifact_name(platform: str | None = None) -> str:
    """Nom du fichier produit par cargo cdylib selon l'OS."""
    plat = sys.platform if platform is None else platform
    if plat == "win32":
        return "gaia_network.dll"
    if plat == "darwin":
        return "libgaia_network.dylib"
    return "libgaia_network.so"


def main() -> None:
    root = Path(__file__).parent.parent
    rust_dir = root / "rust"
    target_dir = rust_dir / "target" / "release"
    lib_name = native_artifact_name()
    output_dir = root / "modules"

    print(f"[build_dll] Building gaia-network in {rust_dir} → {lib_name}...")

    result = subprocess.run(
        ["cargo", "build", "--release", "-p", "gaia-network"],
        cwd=str(rust_dir),
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        print("[build_dll] Build FAILED:")
        print(result.stderr)
        sys.exit(1)

    alts = [lib_name]
    if lib_name.endswith(".so"):
        alts.append("gaia_network.so")
    elif lib_name.endswith(".dll"):
        alts.append("gaia_network.d")

    dll_path = None
    for alt in alts:
        candidate = target_dir / alt
        if candidate.exists():
            dll_path = candidate
            break

    if dll_path is None:
        print(f"[build_dll] artefact introuvable dans {target_dir}")
        print(f"[build_dll] Contents: {list(target_dir.iterdir()) if target_dir.is_dir() else '(absent)'}")
        sys.exit(1)

    output_dir.mkdir(parents=True, exist_ok=True)
    dest = output_dir / lib_name
    shutil.copy2(str(dll_path), str(dest))

    size_mb = dest.stat().st_size / (1024 * 1024)
    print(f"[build_dll] OK {dest} ({size_mb:.1f} MB)")

    root_dest = root / lib_name
    shutil.copy2(str(dll_path), str(root_dest))
    print(f"[build_dll] copie racine : {root_dest}")


if __name__ == "__main__":
    main()
