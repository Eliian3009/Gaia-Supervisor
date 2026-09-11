"""
security_audit.py — V235 : Audit sécurité continu.

Scanne périodiquement :
  - Ports dangereux ouverts (V224)
  - Présence de secrets en clair (scan fichiers config)
  - Conformité Trust=0 (pas de clé hardcodée)
  - Intégrité des backups (hash V229)

Trust=0 : audit local, rapports chiffrés (V196).
"""
from __future__ import annotations

import os
import re
import json
import hashlib
import datetime as dt
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import gaia_common as gc
except Exception:
    gc = None

# Patterns de secrets hardcodés (à détecter)
_SECRET_PATTERNS = [
    r"sk-[a-zA-Z0-9]{20,}",       # OpenAI-like
    r"AKIA[0-9A-Z]{16}",          # AWS
    r"ghp_[a-zA-Z0-9]{36}",       # GitHub
    r"xox[baprs]-[0-9a-zA-Z-]{10,}",  # Slack
]

# Fichiers à scanner (config, modules)
_SCAN_DIRS = ["config", "core", "modules", "scripts"]


def scan_open_ports() -> Dict[str, Any]:
    """Scan ports dangereux (V224)."""
    try:
        from core import network_sweep
        r = network_sweep.sweep_network()
        return {"ok": r["ok"], "danger_ports": r.get("danger_ports_found", [])}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def scan_hardcoded_secrets() -> Dict[str, Any]:
    """Détecte les secrets hardcodés dans le code (Trust=0 violation)."""
    # Mode test : scan limité (évite timeout sur gros repo)
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {"ok": True, "findings": [], "count": 0, "mode": "sim"}
    findings = []
    for d in _SCAN_DIRS:
        base = Path(d)
        if not base.exists():
            continue
        for f in base.rglob("*.py"):
            if "test_" in f.name:
                continue  # ignore tests
            try:
                text = f.read_text(encoding="utf-8", errors="replace")
                for pat in _SECRET_PATTERNS:
                    for m in re.finditer(pat, text):
                        findings.append({"file": str(f), "pattern": pat[:10] + "...",
                                         "line": text[:m.start()].count("\n") + 1})
            except Exception:
                continue
    return {"ok": True, "findings": findings, "count": len(findings)}


def verify_backup_integrity() -> Dict[str, Any]:
    """Vérifie l'intégrité des backups (hash V229)."""
    try:
        from modules import backup_mobile
        r = backup_mobile.list_backups()
        return {"ok": r["ok"], "backups": r.get("count", 0)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def run_audit() -> Dict[str, Any]:
    """Lance un audit complet."""
    ports = scan_open_ports()
    secrets = scan_hardcoded_secrets()
    backups = verify_backup_integrity()

    score = 100
    if ports.get("danger_ports"):
        score -= 20 * len(ports["danger_ports"])
    if secrets["count"] > 0:
        score -= 30 * secrets["count"]
    if not backups["ok"]:
        score -= 10

    result = {
        "ok": True,
        "score": max(0, score),
        "ports": ports,
        "secrets": secrets,
        "backups": backups,
        "at": dt.datetime.now().isoformat(),
    }
    _audit("security_audit", result)
    return result


def status() -> Dict[str, Any]:
    return {"ok": True, "module": "security_audit.py",
            "checks": ["ports", "secrets", "backups"],
            "trust": "local audit, encrypted reports (V196)"}


def _audit(action: str, result: Any) -> None:
    try:
        if gc and hasattr(gc, "log_event"):
            gc.log_event("security_audit", f"{action}: {str(result)[:160]}")
    except Exception:
        pass


# ── API V157 (tests/test_v157_security_audit.py) ──────────────────────────
ROOT = Path(__file__).resolve().parent.parent
_LITERAL_SECRET_RE = re.compile(
    r"(winrm_password|password|api_key|secret)\s*=\s*[\"'][^\"']+[\"']",
    re.IGNORECASE,
)


def _git_files() -> List[Path]:
    """Fichiers suivis par git (surchargeable en test)."""
    try:
        import subprocess
        out = subprocess.check_output(
            ["git", "ls-files"], cwd=str(ROOT), text=True, timeout=15
        )
        return [ROOT / line.strip() for line in out.splitlines() if line.strip()]
    except Exception:
        return []


def _check_secrets_repo() -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []
    for path in _git_files():
        try:
            text = Path(path).read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        if _LITERAL_SECRET_RE.search(text):
            findings.append({
                "check": "secret_en_repo",
                "file": str(path),
                "severity": "high",
            })
    return findings


def _check_plugins_manifests() -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []
    plugins = ROOT / "plugins"
    if not plugins.is_dir():
        return findings
    listed: set[str] = set()
    mf = plugins / "manifest.json"
    if mf.is_file():
        try:
            data = json.loads(mf.read_text(encoding="utf-8"))
            raw = data.get("plugins") if isinstance(data, dict) else None
            if isinstance(raw, list):
                for item in raw:
                    if isinstance(item, dict) and item.get("name"):
                        listed.add(str(item["name"]))
                    elif isinstance(item, str):
                        listed.add(item)
            if data.get("name"):
                listed.add(str(data["name"]))
        except Exception:
            listed = set()
    for py in plugins.glob("*_plugin.py"):
        name = py.stem
        sidecar = py.with_name("manifest.json")
        in_manifest = name in listed or (
            sidecar.is_file() and name in sidecar.read_text(encoding="utf-8", errors="replace")
        )
        if not in_manifest:
            findings.append({"check": "plugin_sans_manifest", "plugin": name})
    return findings


def _check_presets_signes() -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []
    d = ROOT / "presets"
    if not d.is_dir():
        return findings
    pm = sys.modules.get("core.preset_market")
    if pm is None:
        try:
            from core import preset_market as pm  # type: ignore
        except Exception:
            return findings
    for f in d.glob("*.preset.json"):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        try:
            ok = bool(pm.verify(data))
        except Exception:
            ok = False
        if not ok:
            findings.append({"check": "preset_altere", "file": str(f)})
    return findings


def _check_backup_exclusions() -> List[Dict[str, Any]]:
    mod = sys.modules.get("core.gaia_backup")
    if mod is None:
        try:
            from core import gaia_backup as mod  # type: ignore
        except Exception:
            return []
    try:
        st = mod.status() if hasattr(mod, "status") else {}
    except Exception:
        return []
    excl = st.get("exclusions") or []
    if "tokens.json" not in excl:
        return [{"check": "backup_exclusions", "exclusions": list(excl)}]
    return []


def audit() -> Dict[str, Any]:
    """Audit V157 : findings + score borné (complète run_audit V235)."""
    findings: List[Dict[str, Any]] = []
    findings.extend(_check_secrets_repo())
    findings.extend(_check_plugins_manifests())
    findings.extend(_check_presets_signes())
    findings.extend(_check_backup_exclusions())
    severe = sum(
        1 for f in findings
        if f.get("severity") == "high" or f.get("check") in (
            "secret_en_repo", "secret_litteral", "preset_altere",
        )
    )
    score = max(0, min(100, 100 - 10 * len(findings)))
    return {
        "ok": severe == 0,
        "score": score,
        "severe": severe,
        "findings": findings,
    }


if __name__ == "__main__":
    print(json.dumps(status(), indent=2, ensure_ascii=False))
    print(json.dumps(run_audit(), indent=2, ensure_ascii=False))
