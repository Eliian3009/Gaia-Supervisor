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


class DesktopNotFoundError(FileNotFoundError):
    """Dossier Bureau introuvable (OneDrive / profil sans Desktop)."""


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


def ps_single_quote(value: object) -> str:
    """Littéral PowerShell entre quotes simples (`'` → `''`)."""
    return "'" + str(value).replace("'", "''") + "'"


def windows_shortcut_ps(spec: dict, desktop: Path) -> str:
    """Commande -Command (sans COM) : apostrophes échappées dans Description / chemins."""
    lnk = Path(desktop) / spec["name"]
    return (
        "$W=New-Object -ComObject WScript.Shell; "
        f"$s=$W.CreateShortcut({ps_single_quote(lnk)}); "
        f"$s.TargetPath={ps_single_quote(spec['target'])}; "
        f"$s.WorkingDirectory={ps_single_quote(spec['work_dir'])}; "
        f"$s.Description={ps_single_quote(spec['description'])}; "
        "$s.Save()"
    )


def _windows_known_desktop() -> Path | None:
    """Known Folder Desktop (OneDrive / redirection) via PowerShell."""
    try:
        import subprocess

        r = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                "[Environment]::GetFolderPath('Desktop')",
            ],
            capture_output=True,
            text=True,
            timeout=8,
            check=False,
        )
        lines = [ln.strip() for ln in (r.stdout or "").splitlines() if ln.strip()]
        if lines:
            return Path(lines[-1])
    except Exception:
        return None
    return None


def resolve_desktop_dir(
    *,
    platform_name: str | None = None,
    environ: dict | None = None,
    home: Path | None = None,
    known_folder: Path | None = None,
    mkdir: bool = False,
) -> Path:
    """Résout le dossier Bureau (Known Folder, OneDrive, Desktop/Bureau)."""
    plat = (platform_name or sys.platform).lower()
    env = environ if environ is not None else os.environ
    home_p = Path(home) if home is not None else Path.home()
    profile = env.get("USERPROFILE") or env.get("HOME") or str(home_p)

    candidates: list[Path] = []
    kf = known_folder
    if kf is None and plat.startswith("win") and environ is None and home is None:
        kf = _windows_known_desktop()
    if kf is not None:
        candidates.append(Path(kf))

    for cand in (
        Path(profile) / "Desktop",
        Path(profile) / "OneDrive" / "Desktop",
        Path(profile) / "OneDrive" / "Bureau",
        Path(profile) / "Bureau",
        home_p / "Desktop",
        home_p / "Bureau",
    ):
        if cand not in candidates:
            candidates.append(cand)

    for cand in candidates:
        if cand.is_dir():
            return cand

    target = candidates[0] if candidates else Path(profile) / "Desktop"
    if mkdir:
        try:
            target.mkdir(parents=True, exist_ok=True)
            return target
        except OSError as exc:
            raise DesktopNotFoundError(
                f"Impossible de créer le dossier Bureau ({target}): {exc}. "
                "Vérifiez le Bureau OneDrive ([Environment]::GetFolderPath('Desktop')) "
                "ou créez le dossier Desktop manuellement."
            ) from exc
    raise DesktopNotFoundError(
        "Dossier Bureau introuvable (essayé: "
        + ", ".join(str(c) for c in candidates)
        + "). Utilisez [Environment]::GetFolderPath('Desktop') "
        "ou créez Desktop / Bureau."
    )


def _desktop_dir() -> Path:
    return resolve_desktop_dir(mkdir=False)


def create_windows_shortcut(spec: dict, desktop: Path) -> Path:
    lnk = desktop / spec["name"]
    ps = windows_shortcut_ps(spec, desktop)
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
    try:
        desktop = resolve_desktop_dir(mkdir=True)
    except DesktopNotFoundError:
        raise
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
    try:
        path = create_shortcut()
    except DesktopNotFoundError as exc:
        print(f"erreur={exc}", file=sys.stderr)
        return 1
    print(f"raccourci={path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
