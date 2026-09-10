#!/usr/bin/env python3
"""build_dll.py — Compile gaia_network.dll from Rust and copies it to modules/."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

def main():
    root = Path(__file__).parent.parent
    rust_dir = root / "rust"
    target_dir = rust_dir / "target" / "release"
    dll_name = "gaia_network.dll"
    output_dir = root / "modules"
    
    print(f"[build_dll] Building gaia-network in {rust_dir}...")
    
    # Build the Rust library
    result = subprocess.run(
        ["cargo", "build", "--release", "-p", "gaia-network"],
        cwd=str(rust_dir),
        capture_output=True,
        text=True,
    )
    
    if result.returncode != 0:
        print(f"[build_dll] Build FAILED:")
        print(result.stderr)
        sys.exit(1)
    
    # Find the DLL
    dll_path = target_dir / dll_name
    if not dll_path.exists():
        # Try alternative names
        for alt in ["gaia_network.dll", "gaia_network.d"]:
            candidate = target_dir / alt
            if candidate.exists():
                dll_path = candidate
                break
    
    if not dll_path.exists():
        print(f"[build_dll] DLL not found in {target_dir}")
        print(f"[build_dll] Contents: {list(target_dir.iterdir())}")
        sys.exit(1)
    
    # Copy to modules/
    output_dir.mkdir(parents=True, exist_ok=True)
    dest = output_dir / dll_name
    shutil.copy2(str(dll_path), str(dest))
    
    size_mb = dest.stat().st_size / (1024 * 1024)
    print(f"[build_dll] ✅ DLL built: {dest} ({size_mb:.1f} MB)")
    
    # Also copy to project root for easy access
    root_dest = root / dll_name
    shutil.copy2(str(dll_path), str(root_dest))
    print(f"[build_dll] ✅ DLL copied to: {root_dest}")

if __name__ == "__main__":
    main()
