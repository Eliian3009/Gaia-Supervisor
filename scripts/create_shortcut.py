"""Crée / recrée le raccourci Bureau vers le lanceur Gaia-Opal.

Windows : Bureau\\Gaia-Opal.lnk → Lancer-GaiaOpal.bat (pas dist\\Gaia-Opal-v11*.exe).
Linux   : ~/Desktop/Gaia-Opal.desktop → scripts/launch-gaia-opal.sh.

Usage :
    python scripts/create_shortcut.py
    python scripts/create_shortcut.py --dry-run
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def shortcut_spec(root: Path | None = None, platform_name: str | None = None) -> dict:
    """Cible du raccourci (testable, sans toucher au Bureau)."""
    root = Path(root or ROOT).resolve()
    plat = (platform_name or sys.platform).lower()
    if plat.startswith("win"):
        target = root / "Lancer-GaiaOpal.bat"
        name = "Gaia-Opal.lnk"
    else:
        target = root / "scripts" / "launch-gaia-opal.sh"
        name = "Gaia-Opal.desktop"
    return {
        "target": target,
        "work_dir": root,
        "name": name,
        "description": "Ga-ia — assistant local Gaia-Opal (venv, pas l'EXE dist)",
    }


def _desktop_dir() -> Path:
    env = os.environ.get("USERPROFILE") or os.environ.get("HOME") or str(Path.home())
    for cand in (
        Path(env) / "Desktop",
        Path(env) / "Bureau",
        Path.home() / "Desktop",
        Path.home() / "Bureau",
    ):
        if cand.is_dir():
            return cand
    return Path(env) / "Desktop"


def create_windows_shortcut(spec: dict, desktop: Path) -> Path:
    lnk = desktop / spec["name"]
    target = spec["target"]
    work = spec["work_dir"]
    desc = spec["description"]
    # WScript.Shell via PowerShell — pas de pywin32.
    ps = (
        "$W=New-Object -ComObject WScript.Shell; "
        f"$s=$W.CreateShortcut('{lnk}'); "
        f"$s.TargetPath='{target}'; "
        f"$s.WorkingDirectory='{work}'; "
        f"$s.Description='{desc}'; "
        "$s.Save()"
    )
    import subprocess

    subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps],
        check=True,
    )
    return lnk


def create_linux_desktop(spec: dict, desktop: Path) -> Path:
    desktop.mkdir(parents=True, exist_ok=True)
    path = desktop / spec["name"]
    target = spec["target"]
    work = spec["work_dir"]
    body = (
        "[Desktop Entry]\n"
        "Type=Application\n"
        "Name=Gaia-Opal\n"
        f"Comment={spec['description']}\n"
        f"Exec={target}\n"
        f"Path={work}\n"
        "Terminal=false\n"
        "Categories=Utility;\n"
    )
    path.write_text(body, encoding="utf-8")
    try:
        path.chmod(0o755)
    except Exception:
        pass
    return path


def create_shortcut(*, dry_run: bool = False, root: Path | None = None) -> Path:
    spec = shortcut_spec(root)
    if dry_run:
        return spec["target"]
    desktop = _desktop_dir()
    desktop.mkdir(parents=True, exist_ok=True)
    if sys.platform == "win32":
        return create_windows_shortcut(spec, desktop)
    return create_linux_desktop(spec, desktop)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Raccourci Bureau Gaia-Opal")
    p.add_argument("--dry-run", action="store_true", help="affiche la cible, n'écrit rien")
    args = p.parse_args(argv)
    spec = shortcut_spec()
    if args.dry_run:
        print(f"target={spec['target']}")
        print(f"work_dir={spec['work_dir']}")
        return 0
    path = create_shortcut()
    print(f"raccourci={path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
