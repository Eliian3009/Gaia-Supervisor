#!/usr/bin/env python3
"""Noms des artefacts build Gaia-Opal (source : fichier VERSION à la racine)."""
from __future__ import annotations

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION_MANIFEST = ROOT / "VERSION_MANIFEST.json"


def read_version() -> str:
    if not VERSION_MANIFEST.is_file():
        raise SystemExit(f"VERSION_MANIFEST.json introuvable : {VERSION_MANIFEST}")
    import json
    data = json.loads(VERSION_MANIFEST.read_text(encoding="utf-8"))
    return data["_gaia_meta"]["gaia_version"]


def dist_stamp(version: str | None = None) -> str:
    v = version or read_version()
    return f"Gaia-Opal-{v}"


def exe_name(version: str | None = None) -> str:
    return f"{dist_stamp(version)}.exe"


def msi_name(version: str | None = None) -> str:
    v = version or read_version()
    return f"Gaia-Opal-Setup-{v}.exe"


def dist_dir(version: str | None = None) -> Path:
    return ROOT / "dist" / dist_stamp(version)


def dist_exe(version: str | None = None) -> Path:
    return dist_dir(version) / exe_name(version)


def main() -> int:
    p = argparse.ArgumentParser(description="Noms versionnés Gaia-Opal")
    p.add_argument(
        "--field",
        choices=("version", "stamp", "exe", "msi", "dist-dir", "dist-exe"),
        default="version",
    )
    args = p.parse_args()
    version = read_version()
    mapping = {
        "version": version,
        "stamp": dist_stamp(version),
        "exe": exe_name(version),
        "msi": msi_name(version),
        "dist-dir": str(dist_dir(version)),
        "dist-exe": str(dist_exe(version)),
    }
    print(mapping[args.field])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
