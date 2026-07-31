"""Deploiement Gaia-Supervisor.exe -> D:\Gaia\bin + raccourci Startup.
A lancer APRES le build PyInstaller (one-file : dist/Gaia-Supervisor.exe).
Utilise la puissance locale : copie le .exe + libs exclues (cv2/numpy)
+ met le raccourci demarrage a jour.
"""
import os
import shutil
import sys
import subprocess
import logging
from pathlib import Path
from typing import List, Optional

# Configuration centralisee (gaia_common.cfg)
try:
    from gaia_common.cfg import get_config
except Exception as e:  # pragma: no cover - fallback si config indisponible
    def get_config(key: str, default: Optional[str] = None) -> Optional[str]:
        return os.environ.get(key.upper().replace(".", "_"), default)

log = logging.getLogger(__name__)

def _resolve_path(path_str: str) -> Path:
    """Resout une chaine en Path absolu, en expandant vars d'env et ~."""
    return Path(os.path.expandvars(os.path.expanduser(path_str))).resolve()

def _copy_dir(src: Path, dst: Path) -> bool:
    """Copie recursivement src -> dst. Retourne True si OK."""
    if not src.exists():
        log.warning("Source manquante (skip): %s", src)
        return False
    try:
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.is_dir():
            shutil.copytree(src, dst, dirs_exist_ok=True)
        else:
            shutil.copy2(src, dst)
        log.debug("Copie: %s -> %s", src, dst)
        return True
    except Exception as exc:
        log.error("Echec copie %s -> %s: %s", src, dst, exc)
        return False

def _run_powershell(script: str, args: List[str]) -> int:
    """Execute un script PowerShell avec arguments securises."""
    cmd = [
        "powershell",
        "-NoProfile",
        "-ExecutionPolicy", "Bypass",
        "-Command", script,
    ] + args
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.stdout:
            log.debug("PS stdout: %s", result.stdout.strip())
        if result.stderr:
            log.warning("PS stderr: %s", result.stderr.strip())
        return result.returncode
    except subprocess.TimeoutExpired:
        log.error("PowerShell timeout")
        return -1
    except Exception as exc:
        log.error("Erreur execution PowerShell: %s", exc)
        return -1

def deploy() -> bool:
    """Deploie l'executable, les libs exclues et le raccourci demarrage."""
    # 1) Chargement config (source unique: gaia_common.cfg)
    project_root = _resolve_path(get_config("paths.project_root", "."))
    dst_dir = _resolve_path(get_config("paths.deploy_bin", r"D:\Gaia\bin"))
    venv_site = _resolve_path(get_config("paths.venv_site_packages", r"D:\Gaia\.venv\Lib\site-packages"))
    icon_path = _resolve_path(get_config("paths.icon", r"D:\Gaia\assets\gaia.ico"))
    excluded_mods = get_config("deploy.excluded_modules", "cv2").split(",")

    src_exe = project_root / "dist" / "Gaia-Supervisor.exe"
    dst_exe = dst_dir / "Gaia-Supervisor.exe"
    binlib = dst_dir / "lib"
    startup_lnk = Path(os.environ["APPDATA"]) / r"Microsoft\Windows\Start Menu\Programs\Startup\Gaia-Supervisor.lnk"

    # 2) Verifications prealables
    if not src_exe.is_file():
        log.error("Executable introuvable: %s", src_exe)
        return False
    if not venv_site.is_dir():
        log.error("Venv site-packages introuvable: %s", venv_site)
        return False

    # 3) Copie .exe
    try:
        dst_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_exe, dst_exe)
        log.info("Executable deploye: %s", dst_exe)
    except Exception as exc:
        log.error("Echec copie .exe: %s", exc)
        return False

    # 4) Copie libs exclues (cv2, etc.)
    binlib.mkdir(parents=True, exist_ok=True)
    all_ok = True
    for mod in excluded_mods:
        mod = mod.strip()
        if not mod:
            continue
        src_mod = venv_site / mod
        dst_mod = binlib / mod
        if not _copy_dir(src_mod, dst_mod):
            all_ok = False
    if not all_ok:
        log.warning("Certaines libs exclues n'ont pas ete copiees")

    # 5) Raccourci Startup via PowerShell (arguments securises)
    ps_script = r"""
param($TargetPath, $WorkingDir, $IconPath, $ShortcutPath)
$ws = New-Object -ComObject WScript.Shell
$s = $ws.CreateShortcut($ShortcutPath)
$s.TargetPath = $TargetPath
$s.Arguments = ""
$s.WorkingDirectory = $WorkingDir
$s.WindowStyle = 7
$s.IconLocation = $IconPath + ",0"
$s.Description = "Gaia-Supervisor (app de bureau)"
$s.Save()
Write-Host "raccourci mis a jour: $ShortcutPath"
"""
    ps_args = [
        "-TargetPath", str(dst_exe),
        "-WorkingDir", str(dst_dir),
        "-IconPath", str(icon_path),
        "-ShortcutPath", str(startup_lnk),
    ]
    rc = _run_powershell(ps_script, ps_args)
    if rc != 0:
        log.error("Creation raccourci echouee (rc=%d)", rc)
        return False

    log.info("Deploiement termine avec succes")
    return True

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )
    sys.exit(0 if deploy() else 1)