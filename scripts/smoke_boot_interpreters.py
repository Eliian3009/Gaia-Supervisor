#!/usr/bin/env python3
"""Smoke boot interpréteurs — sans GUI.

Vérifie que les enfants reçoivent `sys.executable` sous `.venv` (chemin venv,
pas une saisie PATH `python`). Sous Windows, WMI peut quand même montrer une
paire stub `.venv\\Scripts\\python.exe` + `Program Files\\Python311` : c'est le
venvlauncher, pas deux Gaia. Critère produit = fenêtre Qt, pas un seul PID.

Usage (depuis la racine du dépôt, venv recommandé) :

    python scripts/smoke_boot_interpreters.py
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def main() -> int:
    os.environ.setdefault("GAIA_BASE", str(ROOT))
    from core.opal_boot import (
        ensure_spawn_python,
        is_base_install_python,
        resolve_interpreter,
        venv_root_from,
    )

    venv = venv_root_from(ROOT)
    spawn = ensure_spawn_python(venv)
    resolved = resolve_interpreter(sys.executable, venv_root=venv)
    print(f"sys.executable = {sys.executable}")
    print(f"sys._base_executable = {getattr(sys, '_base_executable', '')}")
    print(f"spawn            = {spawn}")
    print(f"resolved         = {resolved}")

    if is_base_install_python(resolved):
        print("FAIL: interpréteur résolu = install système (Program Files /usr/bin)")
        return 1

    marker_code = (
        "import os, sys; "
        "print(sys.executable); "
        "print(getattr(sys, '_base_executable', '')); "
        "print('venv' if '.venv' in sys.executable.replace('\\\\', '/') else 'no-venv')"
    )
    proc = subprocess.run(
        [resolved, "-c", marker_code],
        capture_output=True,
        text=True,
        timeout=20,
        cwd=str(ROOT),
    )
    print("--- enfant ---")
    print(proc.stdout)
    if proc.returncode != 0:
        print(proc.stderr)
        print("FAIL: enfant non nul")
        return 1
    lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
    child_exe = lines[0] if lines else ""
    if not child_exe:
        print("FAIL: enfant n'a pas imprimé sys.executable")
        return 1
    if "program files" in child_exe.lower():
        print("FAIL: enfant sys.executable sous Program Files")
        return 1
    if os.path.normcase(os.path.abspath(child_exe)) != os.path.normcase(os.path.abspath(resolved)):
        print(f"FAIL: enfant {child_exe!r} != résolu {resolved!r}")
        return 1
    print("PASS: enfant aligné sur l'interpréteur venv (pas Program Files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
