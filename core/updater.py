#!/usr/bin/env python3
"""
core/updater.py — Updater auto differentiel V1200.

Vérifie version, télécharge diff binaire (bsdiff/bspatch), applique en local.
Trust=0 — aucun token cloud, aucune modification système non-sollicitée.

Usage (manuel) :
    python core/updater.py check       # → latest version
    python core/updater.py update      # → diff binaire + apply
    python core/updater.py rollback    # → restore backup

Usage (service) :
    # Lancement via cron GAIA ou EventBus gaia.update.check
"""
import os
import sys
import json
import time
import shutil
import hashlib
import logging
import subprocess
import urllib.request
import urllib.error
from pathlib import Path
from typing import Any, Optional
from dataclasses import dataclass

log = logging.getLogger("gaia.core.updater")

# ── Config (gc.cfg → Trust=0) ──
ROOT = Path(__file__).resolve().parent.parent
VERSION_FILE = ROOT / "VERSION"
CURRENT_VERSION = (VERSION_FILE.read_text().strip() if VERSION_FILE.exists() else "0.0.0")
UPDATE_URL = os.environ.get("GAIA_UPDATE_URL", "https://github.com/Eliian3009/Gaia-Supervisor/releases/latest")
UPDATE_TIMEOUT = 30  # seconds (network)
CHUNK_SIZE = 64 * 1024  # 64KB

# Local AppData install dir (matching install_gaia_opal)
INSTALL_DIR = Path(os.environ.get(
    "GAIA_INSTALL_DIR",
    os.path.expandvars(r"%LOCALAPPDATA%\Gaia-Opal")
))


@dataclass
class VersionInfo:
    """Version metadata from GitHub releases."""
    version: str
    name: str
    body: str
    diff_url: str
    diff_sha256: str
    exe_size: int


class GaiaUpdater:
    """Updater auto differentiel — diff binaire via bsdiff/bspatch.

    Trust=0:
      - Aucun token cloud (releases publiques GitHub)
      - Backup .bak avant apply
      - Rollback possible
      - Pas de modification système (install dir = %LOCALAPPDATA%)
    """

    def __init__(self, install_dir: Path = None, current_version: str = CURRENT_VERSION) -> None:
        self.install_dir = Path(install_dir or INSTALL_DIR)
        self.current_version = current_version
        self.exe_name = f"Gaia-Opal-{current_version}.exe"
        self.exe_path = self.install_dir / self.exe_name

    def _compute_sha256(self, filepath: Path) -> str:
        """SHA-256 du fichier (verification intégrité)."""
        h = hashlib.sha256()
        with open(filepath, "rb") as f:
            while True:
                chunk = f.read(CHUNK_SIZE)
                if not chunk:
                    break
                h.update(chunk)
        return h.hexdigest()

    def check(self) -> Optional[VersionInfo]:
        """Vérifie la dernière version disponible.

        Returns:
            VersionInfo if update available, None otherwise.
        """
        try:
            meta_url = f"{UPDATE_URL}.json"
            req = urllib.request.Request(meta_url, headers={"Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=UPDATE_TIMEOUT) as resp:
                meta = json.loads(resp.read().decode("utf-8"))
            latest = meta.get("version", meta.get("tag_name", "").lstrip("v"))
            if latest and latest != self.current_version and not latest.startswith(self.current_version):
                diff_url = meta.get("diff_url", f"{UPDATE_URL}/download/{latest}/{self.exe_name}.diff")
                diff_sha = meta.get("diff_sha256", "")
                exe_size = meta.get("exe_size", 0)
                log.info(f"[V1200] Update available: {self.current_version} → {latest}")
                return VersionInfo(
                    version=latest,
                    name=meta.get("name", latest),
                    body=meta.get("body", ""),
                    diff_url=diff_url,
                    diff_sha256=diff_sha,
                    exe_size=exe_size,
                )
            log.info(f"[V1200] Up-to-date ({self.current_version})")
            return None
        except (urllib.error.URLError, json.JSONDecodeError, KeyError) as exc:
            log.warning(f"[V1200] check failed: {exc}")
            return None

    def download_diff(self, info: VersionInfo, dest: Path = None) -> Path:
        """Télécharge le diff binaire (.diff)."""
        dest = Path(dest or self.install_dir / f"{self.exe_name}.diff")
        self.install_dir.mkdir(parents=True, exist_ok=True)
        log.info(f"[V1200] Downloading diff → {dest}")
        try:
            req = urllib.request.Request(info.diff_url, headers={"Accept": "application/octet-stream"})
            with urllib.request.urlopen(req, timeout=UPDATE_TIMEOUT) as resp, open(dest, "wb") as f:
                while True:
                    chunk = resp.read(CHUNK_SIZE)
                    if not chunk:
                        break
                    f.write(chunk)
            actual = self._compute_sha256(dest)
            if info.diff_sha256 and actual != info.diff_sha256:
                raise ValueError(f"sha mismatch: got {actual}, expected {info.diff_sha256}")
            log.info(f"[V1200] Diff downloaded ({dest.stat().st_size//1024} KB)")
            return dest
        except Exception as exc:
            log.error(f"[V1200] diff download failed: {exc}")
            if dest.exists():
                dest.unlink(missing_ok=True)
            raise

    def apply_update(self, info: VersionInfo) -> bool:
        """Applique le diff binaire via bspatch (désative + restore backup).

        Returns:
            True on success, False on failure.
        """
        if not self.exe_path.exists():
            log.error(f"[V1200] Current EXE not found: {self.exe_path}")
            return False

        backup_path = self.exe_path.with_suffix(".exe.bak")
        new_exe = self.install_dir / f"Gaia-Opal-{info.version}.exe"
        diff_path = None

        try:
            # 1. Backup current EXE
            shutil.copy2(self.exe_path, backup_path)
            log.info(f"[V1200] Backup: {backup_path}")

            # 2. Download diff
            diff_path = self.download_diff(info)

            # 3. Apply via bspatch
            # NOTE: bspatch Windows build (https://github.com/cnlohr/bsdiff) — ship it
            bspatch = shutil.which("bspatch") or str(ROOT / "bin" / "bspatch.exe")
            if not os.path.exists(bspatch):
                log.error(f"[V1200] bspatch non trouvé ({bspatch})")
                self._restore_backup(backup_path)
                return False

            r = subprocess.run(
                [bspatch, str(self.exe_path), str(new_exe), str(diff_path)],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
                timeout=120,
            )
            if r.returncode != 0:
                log.error(f"[V1200] bspatch failed: {r.stderr}")
                self._restore_backup(backup_path)
                return False

            # 4. Verify new EXE
            if new_exe.stat().st_size < 1024 * 1024:  # < 1MB = suspect
                raise ValueError(f"New EXE too small ({new_exe.stat().st_size} bytes)")

            # 5. Replace
            self.exe_path.unlink(missing_ok=True)
            shutil.move(str(new_exe), str(self.exe_path))
            backup_path.unlink(missing_ok=True)
            diff_path.unlink(missing_ok=True)

            log.info(f"[V1200] Updated → {self.exe_path} (v{info.version})")
            return True

        except Exception as exc:
            log.error(f"[V1200] apply failed: {exc}")
            self._restore_backup(backup_path)
            if diff_path:
                diff_path.unlink(missing_ok=True)
            return False

    def _restore_backup(self, backup_path: Path) -> None:
        """Restore EXE from backup (rollback V1200)."""
        if backup_path.exists():
            shutil.copy2(backup_path, self.exe_path)
            backup_path.unlink(missing_ok=True)
            log.info(f"[V1200] Rollback — EXE restauré depuis backup")

    def rollback(self) -> bool:
        """Rollback vers la dernière backup (.bak)."""
        backup_path = self.exe_path.with_suffix(".exe.bak")
        if not backup_path.exists():
            log.warning(f"[V1200] Pas de backup ({backup_path})")
            return False
        self._restore_backup(backup_path)
        # Vérif EventBus
        try:
            from kernel.eventbus import get_bus
            get_bus().emit("gaia.update.rolleback", {"ts": time.time(), "exe": str(self.exe_path)})
        except Exception:
            pass
        log.info("[V1200] Rollback OK")
        return True


def update_loop(interval: int = 3600) -> None:
    """Daemon thread — check update toutes les N seconds.

    Trust=0 — check public GitHub releases, apply diff only on user approval.
    """
    updater = GaiaUpdater()
    while True:
        info = updater.check()
        if info:
            log.info(f"[V1200] Update ready: {info.version} — run 'update' to apply")
            # Auto-download diff only — NO apply sans confirmation (Trust=0)
            try:
                updater.download_diff(info, dest=updater.install_dir / f"{updater.exe_name}.diff")
            except Exception as exc:
                log.warning(f"[V1200] pre-fetch failed: {exc}")
        time.sleep(interval)


def _main() -> int:
    if len(sys.argv) < 2:
        cmd = "help"
    else:
        cmd = sys.argv[1].lower()
    logging.basicConfig(level=logging.INFO)
    updater = GaiaUpdater()
    if cmd == "check":
        info = updater.check()
        print(json.dumps({
            "current": updater.current_version,
            "latest": info.version if info else updater.current_version,
            "update_available": info is not None,
        }, indent=2) if info else json.dumps({"current": updater.current_version, "latest": updater.current_version, "update_available": False}, indent=2))
        return 0
    elif cmd == "update":
        info = updater.check()
        if info:
            ok = updater.apply_update(info)
            return 0 if ok else 1
        print("No update available")
        return 0
    elif cmd == "rollback":
        return 0 if updater.rollback() else 1
    elif cmd == "loop":
        update_loop(interval=int(sys.argv[2]) if len(sys.argv) > 2 else 3600)
        return 0
    print(f"Usage: {sys.argv[0]} [check|update|rollback|loop]")
    return 1


if __name__ == "__main__":
    sys.exit(_main())
