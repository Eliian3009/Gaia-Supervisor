"""
backup.py - Sauvegarde & Continuité M12 (Gaia-Supervisor)
Git auto-commit config/memory, state persist, rollback 1-clic, backup clé USB
"""
import sys
import os
import json
import time
import shutil
import subprocess
import threading
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional
import gaia_common as gc

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))



# Chemins clés
GAIA_BASE = Path(gc.cfg("base", r"D:\Gaia"))
CONFIG_DIR = GAIA_BASE / "config"
MEMORY_DIR = GAIA_BASE / "memory"
LOGS_DIR = GAIA_BASE / "logs"
BACKUP_DIR = GAIA_BASE / "backup"
USB_BACKUP_DIR = Path(r"F:\gaia\backup")  # Clé USB
STATE_FILE = GAIA_BASE / "supervisor_state.json"


@dataclass
class SupervisorState:
    """État persistant du superviseur."""
    session_id: str = ""
    started_ts: float = 0.0
    current_goal: str = ""
    current_plan: dict = None
    action_history: List[dict] = None
    cam_index: int = 0
    quality: int = 60
    running: bool = False
    listening: bool = False
    last_transcript: str = ""
    last_reply: str = ""
    
    def __post_init__(self):
        if self.action_history is None:
            self.action_history = []


class BackupManager:
    """Gestionnaire sauvegardes locales + clé USB + Git."""
    
    def __init__(self):
        self.lock = threading.Lock()
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        # USB backup optional - ne crashe pas si F: n'existe pas
        try:
            USB_BACKUP_DIR.mkdir(parents=True, exist_ok=True)
            self._usb_available = True
        except Exception:
            self._usb_available = False
        self._load_git_config()
    
    def _load_git_config(self):
        """Détecte le repo Git et configure user si besoin."""
        self.repo_root = HERE
        while self.repo_root and not (self.repo_root / ".git").exists():
            self.repo_root = self.repo_root.parent
        if self.repo_root == Path("/"):
            self.repo_root = None
    
    # --- Git auto-commit ---
    def git_commit(self, message: str = None, paths: List[str] = None) -> bool:
        """Commit + push si remote configuré. Paths relatifs au repo."""
        if not self.repo_root:
            return False
        try:
            if paths:
                for p in paths:
                    subprocess.run(["git", "add", p], cwd=self.repo_root, check=True, capture_output=True, encoding="utf-8", errors="replace")
            else:
                subprocess.run(["git", "add", "-A"], cwd=self.repo_root, check=True, capture_output=True, encoding="utf-8", errors="replace")
            
            msg = message or f"auto: {time.strftime('%Y-%m-%d %H:%M:%S')}"
            subprocess.run(["git", "commit", "-m", msg], cwd=self.repo_root, check=True, capture_output=True, encoding="utf-8", errors="replace")
            
            # Push si origin existe
            remotes = subprocess.run(["git", "remote"], cwd=self.repo_root, capture_output=True, encoding="utf-8", errors="replace", text=True).stdout.strip()
            if "origin" in remotes:
                subprocess.run(["git", "push", "origin", "HEAD"], cwd=self.repo_root, check=False, capture_output=True, encoding="utf-8", errors="replace", timeout=30)
            return True
        except Exception as e:
            gc.log_event("backup", f"git_commit error: {e}", "error")
            return False
    
    def git_tag(self, tag: str) -> bool:
        """Crée un tag pour rollback 1-clic."""
        if not self.repo_root:
            return False
        try:
            subprocess.run(["git", "tag", "-f", tag], cwd=self.repo_root, check=True, capture_output=True, encoding="utf-8", errors="replace")
            subprocess.run(["git", "push", "origin", tag], cwd=self.repo_root, check=False, capture_output=True, encoding="utf-8", errors="replace", timeout=30)
            return True
        except Exception:
            return False
    
    def git_rollback(self, tag: str = None, commit: str = None) -> bool:
        """Rollback vers tag ou commit. tag=last pour dernier tag."""
        if not self.repo_root:
            return False
        try:
            if tag == "last":
                tags = subprocess.run(["git", "tag", "--sort=-creatordate"], cwd=self.repo_root, capture_output=True, encoding="utf-8", errors="replace", text=True).stdout.strip().split()
                tag = tags[0] if tags else None
            if tag:
                subprocess.run(["git", "reset", "--hard", tag], cwd=self.repo_root, check=True, capture_output=True, encoding="utf-8", errors="replace")
            elif commit:
                subprocess.run(["git", "reset", "--hard", commit], cwd=self.repo_root, check=True, capture_output=True, encoding="utf-8", errors="replace")
            else:
                return False
            return True
        except Exception:
            return False
    
    # --- Snapshots locaux ---
    def snapshot_config(self, tag: str = None) -> Dict:
        """Snapshot D:\Gaia\config -> backup/config_<ts>_<tag>.json"""
        ts = time.strftime("%Y%m%d_%H%M%S")
        tag = f"_{tag}" if tag else ""
        dest = BACKUP_DIR / f"config_{ts}{tag}.json"
        data = {}
        for f in CONFIG_DIR.glob("*.json"):
            try:
                data[f.name] = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                pass
        dest.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        # Copie USB
        self._copy_to_usb(dest)
        return {"ok": True, "file": str(dest), "files": len(data)}
    
    def snapshot_memory(self, tag: str = None) -> Dict:
        """Snapshot D:\Gaia\memory (FAISS + learning_log)."""
        ts = time.strftime("%Y%m%d_%H%M%S")
        tag = f"_{tag}" if tag else ""
        dest_dir = BACKUP_DIR / f"memory_{ts}{tag}"
        dest_dir.mkdir(parents=True, exist_ok=True)
        count = 0
        for f in MEMORY_DIR.rglob("*"):
            if f.is_file():
                rel = f.relative_to(MEMORY_DIR)
                dst = dest_dir / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, dst)
                count += 1
        # Copie USB
        self._copy_dir_to_usb(dest_dir)
        return {"ok": True, "dir": str(dest_dir), "files": count}
    
    def snapshot_all(self, tag: str = None) -> Dict:
        """Snapshot complet config + memory + logs récents."""
        ts = time.strftime("%Y%m%d_%H%M%S")
        tag = f"_{tag}" if tag else ""
        manifest = {
            "ts": ts, "tag": tag,
            "config": self.snapshot_config(tag),
            "memory": self.snapshot_memory(tag),
        }
        # Logs récents (derniers 1000 lignes)
        logs_dest = BACKUP_DIR / f"logs_{ts}{tag}.jsonl"
        lines = []
        for f in LOGS_DIR.glob("*.jsonl"):
            try:
                with f.open(encoding="utf-8") as fh:
                    for line in fh:
                        if line.strip():
                            lines.append(json.loads(line))
            except Exception:
                pass
        lines = lines[-1000:]
        with logs_dest.open("w", encoding="utf-8") as f:
            for l in lines:
                f.write(json.dumps(l, ensure_ascii=False) + "\n")
        manifest["logs"] = {"file": str(logs_dest), "lines": len(lines)}
        self._copy_to_usb(logs_dest)
        return manifest
    
    def list_snapshots(self) -> List[Dict]:
        """Liste les snapshots dispo."""
        snaps = []
        for f in sorted(BACKUP_DIR.glob("config_*.json")):
            snaps.append({"type": "config", "file": f.name, "path": str(f), "mtime": f.stat().st_mtime})
        for d in sorted(BACKUP_DIR.glob("memory_*")):
            if d.is_dir():
                snaps.append({"type": "memory", "dir": d.name, "path": str(d), "mtime": d.stat().st_mtime})
        for f in sorted(BACKUP_DIR.glob("logs_*.jsonl")):
            snaps.append({"type": "logs", "file": f.name, "path": str(f), "mtime": f.stat().st_mtime})
        return sorted(snaps, key=lambda x: x["mtime"], reverse=True)
    
    def verify_snapshot(self, name: str) -> Dict:
        """Vérifie intégrité (hash SHA256) d'un snapshot."""
        import hashlib
        results = {}
        for f in BACKUP_DIR.glob(f"{name}*"):
            if f.is_file():
                h = hashlib.sha256(f.read_bytes()).hexdigest()
                results[f.name] = h
            elif f.is_dir():
                for ff in f.rglob("*"):
                    if ff.is_file():
                        h = hashlib.sha256(ff.read_bytes()).hexdigest()
                        results[ff.relative_to(BACKUP_DIR).as_posix()] = h
        return {"ok": True, "hashes": results}
    
    # --- État superviseur ---
    def save_state(self, state: SupervisorState) -> bool:
        """Sauvegarde état superviseur (JSON atomique)."""
        try:
            state.started_ts = state.started_ts or time.time()
            if not state.session_id:
                state.session_id = time.strftime("%Y%m%d_%H%M%S")
            tmp = STATE_FILE.with_suffix(".tmp")
            tmp.write_text(json.dumps(asdict(state), ensure_ascii=False, indent=2), encoding="utf-8")
            tmp.replace(STATE_FILE)
            return True
        except Exception as e:
            gc.log_event("backup", f"save_state error: {e}", "error")
            return False
    
    def load_state(self) -> Optional[SupervisorState]:
        """Charge état superviseur."""
        try:
            if STATE_FILE.exists():
                data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
                return SupervisorState(**data)
        except Exception:
            pass
        return None
    
    # --- Backup clé USB (incrémental robocopy) ---
    def _copy_to_usb(self, src: Path):
        if USB_BACKUP_DIR.exists():
            try:
                dst = USB_BACKUP_DIR / src.name
                shutil.copy2(src, dst)
            except Exception:
                pass
    
    def _copy_dir_to_usb(self, src: Path):
        if USB_BACKUP_DIR.exists():
            try:
                dst = USB_BACKUP_DIR / src.name
                if dst.exists():
                    shutil.rmtree(dst)
                shutil.copytree(src, dst)
            except Exception:
                pass
    
    def usb_sync(self) -> Dict:
        """Sync incrémental vers clé USB (robocopy /MIR)."""
        if not USB_BACKUP_DIR.exists():
            return {"ok": False, "error": "Clé USB non montée (F:\\gaia)"}
        try:
            cmd = ["robocopy", str(GAIA_BASE), str(USB_BACKUP_DIR.parent / "gaia"),
                   "/MIR", "/R:2", "/W:1", "/NP", "/NDL", "/NFL", "/XJ"]
            result = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace", text=True, timeout=300)
            # robocopy exit codes: 0=no change, 1=copied, 2=extra, 3=copied+extra, >=8=error
            return {"ok": result.returncode < 8, "exit_code": result.returncode, "stdout": result.stdout[-500:]}
        except Exception as e:
            return {"ok": False, "error": str(e)}


# Singleton global
_backup_mgr = None
_backup_lock = threading.Lock()


def get_backup_manager() -> BackupManager:
    global _backup_mgr
    with _backup_lock:
        if _backup_mgr is None:
            _backup_mgr = BackupManager()
        return _backup_mgr


# Helpers
def backup_commit(msg: str = None, paths: List[str] = None) -> bool:
    return get_backup_manager().git_commit(msg, paths)


def backup_snapshot_all(tag: str = None) -> Dict:
    return get_backup_manager().snapshot_all(tag)


def backup_save_state(state: SupervisorState) -> bool:
    return get_backup_manager().save_state(state)


def backup_load_state() -> Optional[SupervisorState]:
    return get_backup_manager().load_state()


def backup_usb_sync() -> Dict:
    return get_backup_manager().usb_sync()


# Test ad-hoc
if __name__ == "__main__":
    bm = BackupManager()
    gc.log_event("auto", "BackupManager init OK", "info")
    gc.log_event("auto", f"Git repo: {bm.repo_root}", "info")
    gc.log_event("auto", f"Config dir: {CONFIG_DIR.exists()}", "info")
    gc.log_event("auto", f"Memory dir: {MEMORY_DIR.exists()}", "info")
    # Test commit
    r = bm.git_commit("test commit from backup.py")
    gc.log_event("auto", f"Commit: {r}", "info")
    # Test snapshot
    s = bm.snapshot_config("test")
    gc.log_event("auto", f"Snapshot config: {s}", "info")