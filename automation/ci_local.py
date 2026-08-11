"""ci_local.py — V141 : CI locale (lint + py_compile + tests + git propre).

Complément de scripts/ci/ci_unified.sh (qui teste pytest xdist + smoke UI +
spec PyInstaller) : CI_PY portable, utilise le venv ACTIF (pas de chemin en dur),
et vérifie les 3 critères V141 :
  1. py_compile 100% des modules repo (core/, modules/, kernel/)
  2. pytest des suites (défaut : toutes tests/, ou cible passée en argv)
  3. git status propre après (aucun fichier modifié non commité)

Usage :
    python automation/ci_local.py                 # CI complète
    python automation/ci_local.py tests/test_v110_edge_farm.py   # cible unique
Retour : exit 0 si tout passe, sinon exit 1 + rapport.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable

# dossiers à py_compile (norme : core/modules/kernel)
_COMPILE_DIRS = ["core", "modules", "kernel"]


def _run(cmd: list) -> tuple:
    r = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=600)
    return r.returncode, r.stdout, r.stderr


def check_py_compile() -> tuple:
    """py_compile sur tous les .py des dossiers cibles. Retourne (ok, count, errors)."""
    import py_compile
    files = []
    for d in _COMPILE_DIRS:
        dd = ROOT / d
        if dd.is_dir():
            files.extend(p for p in dd.rglob("*.py") if "__pycache__" not in str(p))
    errors = []
    for f in files:
        try:
            py_compile.compile(str(f), doraise=True)
        except Exception as e:
            errors.append(f"{f.relative_to(ROOT)}: {type(e).__name__}: {e}")
    return (not errors, len(files), errors)


def check_pytest(targets: list[str] | None = None) -> tuple:
    """pytest sur les cibles (défaut tests/). Retourne (ok, sortie)."""
    t = targets or ["tests/"]
    code, out, err = _run([PY, "-m", "pytest", "--import-mode=append", *t, "-q", "--tb=short"])
    return (code == 0, (out or "") + (err or ""))


def check_git_clean() -> tuple:
    """git status --short : doit être vide (hors presence.py, règle)."""
    code, out, err = _run(["git", "status", "--short"])
    dirty = []
    for line in out.splitlines():
        line = line.strip()
        if not line:
            continue
        if "modules/presence.py" in line:  # règle : présence.py NON commité
            continue
        dirty.append(line)
    return (not dirty, dirty)


def run(targets: list[str] | None = None, skip_pytest: bool = False) -> dict:
    """Exécute les 3 étapes. Retourne le rapport détaillé."""
    report = {"py_compile": None, "pytest": None, "git_clean": None, "ok": False}
    # 1) py_compile
    ok, count, errors = check_py_compile()
    report["py_compile"] = {"ok": ok, "count": count, "errors": errors[:5]}
    if not ok:
        report["ok"] = False
        return report
    # 2) pytest (skip si push sans .py)
    if skip_pytest:
        report["pytest"] = {"ok": True, "output": "skippé (aucun .py modifié)"}
    else:
        ok, out = check_pytest(targets)
        report["pytest"] = {"ok": ok, "output": out[-800:]}
        if not ok:
            report["ok"] = False
            return report
    # 3) git propre
    ok, dirty = check_git_clean()
    report["git_clean"] = {"ok": ok, "dirty": dirty[:5]}
    report["ok"] = ok
    return report


def main() -> int:
    ap = argparse.ArgumentParser(description="CI locale Gaia (V141)")
    ap.add_argument("targets", nargs="*", default=[], help="cibles pytest (défaut tests/)")
    ap.add_argument("--skip-pytest", action="store_true", help="sauter pytest (push sans .py)")
    args = ap.parse_args()
    rep = run(args.targets or None, skip_pytest=args.skip_pytest)
    print(f"=== CI LOCALE (V141) ===")
    pc = rep["py_compile"]
    print(f"  1. py_compile : {'OK' if pc['ok'] else 'FAIL'} ({pc['count']} fichiers)"
          + (f" — {pc['errors'][:2]}" if not pc["ok"] else ""))
    if rep["pytest"]:
        print(f"  2. pytest     : {'OK' if rep['pytest']['ok'] else 'FAIL'}"
              + (f"\n     {rep['pytest']['output'].strip()[-300:]}" if not rep["pytest"]["ok"] else ""))
    if rep["git_clean"]:
        print(f"  3. git propre : {'OK' if rep['git_clean']['ok'] else 'FAIL — ' + str(rep['git_clean']['dirty'][:3])}")
    print("=== RÉSULTAT : " + ("TOUT OK ✅" if rep["ok"] else "ÉCHEC ❌") + " ===")
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
