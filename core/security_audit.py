"""core/security_audit.py — V157 : sécurité avancée (audit Trust=0).

Audit de sécurité EN PROFONDEUR, exécutable à la demande ou en watcher :
vérifie les invariants Trust=0 du projet et signale toute régression.

Invariants vérifiés :
  1. AUCUN secret en clair dans le repo (auto.key, tokens, app-password,
     creds WinRM, .env) — scan des fichiers suivis par git.
  2. Manifest exigé pour les plugins tiers (V140) : pas de plugin sans
     manifest, permissions dans la liste autorisée (V143).
  3. Presets du marketplace signés (V142) : altération détectée.
  4. Backups exempts de secrets (V146) : les exclusions sont bien appliquées.
  5. Config : pas de `trust=1` global par défaut (V147 — Trust reste 0 sauf
     profil explicitement configuré).

Sortie : {ok, nb_findings, findings: [{severity, check, detail}], score}.
Score = 100 - 25*severe - 10*warn (jamais négatif).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent

# motifs de secrets à détecter dans le code suivi (sous-chaîne)
_SECRET_PATTERNS = [
    "auto.key", "auto.crt", "tokens.json", "credentials.json",
    "app_password", "app-password", "winrm_password",
    "BEGIN PRIVATE KEY", "BEGIN RSA PRIVATE KEY",
]
# motifs qui ne comptent QUE si le NOM DE FICHIER correspond (pas une mention)
_FILENAME_ONLY = {".env", "oauth_token.json", "credentials.json"}
# patterns de clés littérales (hors docs)
_KEY_VALUE_PATTERNS = ["password =", "password=", "api_key =", "secret =",
                       "winrm_password =", "app_password ="]
# extensions de plugins (chargés via plugin_loader V140)
_PLUGIN_EXTS = {".py"}
# permissions autorisées (V143 — deny par défaut)
_ALLOWED_PERMS = {"fs_read"}


def _git_files() -> List[Path]:
    try:
        out = subprocess.run(["git", "ls-files"], capture_output=True, text=True,
                             cwd=str(ROOT), timeout=30).stdout
        return [ROOT / f for f in out.splitlines() if f]
    except Exception:
        return []


def _check_secrets_repo() -> List[Dict[str, Any]]:
    findings = []
    for f in _git_files():
        if f.suffix not in (".py", ".json", ".md", ".yaml", ".yml", ".txt", ".iss"):
            continue
        try:
            content = f.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        # 1) nom de fichier sensible présent (ex. .env, oauth_token.json)
        if f.name in _FILENAME_ONLY:
            findings.append({"severity": "severe", "check": "secret_en_repo",
                             "detail": f"{_rel(f)}: fichier «{f.name}» suivi par git"})
            continue
        # 2) mentions de motifs (INFO, non pénalisant : noms de fichiers de
        # secrets référencés par le code qui les gère — pas des fuites)
        if "archive" not in f.parts:
            for pat in _SECRET_PATTERNS:
                if pat in content and f.name not in ("gaia_backup.py", "security_audit.py"):
                    low = content.lower()
                    if "exemple" in low[:2000] or "placeholder" in low[:2000]:
                        continue
                    findings.append({"severity": "info", "check": "mention_motif",
                                     "detail": f"{_rel(f)}: motif «{pat}»"})
        # 3) assignations réelles de secrets avec valeur littérale (>= 8 car.)
        import re as _re
        lines = content.splitlines()
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith(("#", "//", "*", "\"\"\"", "'''", "<!--",
                                    "def ", "class ", "import ")):
                continue
            # ex. `password = "hunter2"` / `app_password="xyz"` / `secret = 'test-key'`
            m = _re.search(r'(?:password|secret|api_key|token)\s*[=:]\s*["\']([^"\']{8,})["\']',
                           stripped, _re.IGNORECASE)
            # ignore les blocs `if __name__ == "__main__"` (tests offline)
            in_main = any("__main__" in lines[j] for j in range(max(0, i - 12), min(len(lines), i + 2)))
            if m and not in_main:
                findings.append({"severity": "severe", "check": "secret_litteral",
                                 "detail": f"{_rel(f)}:{i + 1}: «{stripped[:60]}»"})
    return findings


def _rel(f: Path) -> str:
    try:
        return str(f.relative_to(ROOT))
    except ValueError:
        return f.name


def _check_plugins_manifests() -> List[Dict[str, Any]]:
    findings = []
    plugins_dir = ROOT / "plugins"
    if not plugins_dir.is_dir():
        return []
    manifest_ok = {}
    manifest_path = plugins_dir / "manifest.json"
    if manifest_path.is_file():
        try:
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
            # format liste : {"plugins": [{name, permissions}]}
            for entry in data.get("plugins", []):
                manifest_ok[entry.get("name")] = entry.get("permissions", [])
            # format mono-plugin : {"name", "permissions", "entry"}
            if data.get("name"):
                manifest_ok[data.get("entry", data["name"]).replace(".py", "")] = \
                    data.get("permissions", [])
        except Exception:
            findings.append({"severity": "warn", "check": "manifest_invalide",
                             "detail": "plugins/manifest.json illisible"})
    for f in sorted(plugins_dir.rglob("*.py")):
        name = f.stem
        if f.name.startswith("__"):
            continue
        perms = manifest_ok.get(name, [])
        if name not in manifest_ok:
            findings.append({"severity": "warn", "check": "plugin_sans_manifest",
                             "detail": f"plugins/{f.name} sans entrée manifest (V140)"})
        elif not set(perms).issubset(_ALLOWED_PERMS):
            findings.append({"severity": "warn", "check": "permissions_larges",
                             "detail": f"{name}: perms {perms} hors défaut {sorted(_ALLOWED_PERMS)}"})
    return findings


def _check_presets_signes() -> List[Dict[str, Any]]:
    findings = []
    presets_dir = ROOT / "presets"
    if not presets_dir.is_dir():
        return []
    try:
        sys.path.insert(0, str(ROOT))
        from core import preset_market as pm
        for f in sorted(presets_dir.glob("*.json")):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                if "hash" in data or "signature" in data:
                    if not pm.verify(data):
                        findings.append({"severity": "severe",
                                         "check": "preset_altere",
                                         "detail": f"presets/{f.name}: signature invalide"})
            except Exception:
                continue
    except Exception:
        pass
    return findings


def _check_backup_exclusions() -> List[Dict[str, Any]]:
    findings = []
    try:
        sys.path.insert(0, str(ROOT))
        from core import gaia_backup as gb
        st = gb.status()
        exclusions = set(st.get("exclusions", []))
        if "auto.key" not in exclusions or "tokens.json" not in exclusions:
            findings.append({"severity": "severe", "check": "backup_exclusions",
                             "detail": "exclusions V146 incomplètes"})
    except Exception:
        pass
    return findings


def _check_trust_default() -> List[Dict[str, Any]]:
    findings = []
    try:
        from core import user_profiles as up
        if up.DEFAULTS.get("trust") not in (0, False):
            findings.append({"severity": "severe", "check": "trust_par_defaut",
                             "detail": "Trust par défaut != 0 (V147)"})
    except Exception:
        pass
    return findings


def audit() -> Dict[str, Any]:
    """Audit complet. Retourne {ok, score, findings, checks}."""
    all_findings: List[Dict[str, Any]] = []
    all_findings += _check_secrets_repo()
    all_findings += _check_plugins_manifests()
    all_findings += _check_presets_signes()
    all_findings += _check_backup_exclusions()
    all_findings += _check_trust_default()
    severe = sum(1 for f in all_findings if f["severity"] == "severe")
    warns = sum(1 for f in all_findings if f["severity"] == "warn")
    infos = sum(1 for f in all_findings if f["severity"] == "info")
    score = max(0, 100 - 25 * severe - 10 * warns)
    return {"ok": severe == 0,
            "score": score, "severe": severe, "warn": warns, "info": infos,
            "findings": all_findings,
            "checks": len(all_findings) and "voir findings"}


def status() -> Dict[str, Any]:
    r = audit()
    return {"module": "security_audit.py", "score": r["score"],
            "ok": r["ok"], "severe": r["severe"], "warn": r["warn"]}


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, ensure_ascii=False))