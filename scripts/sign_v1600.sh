#!/bin/bash
set -uo pipefail
WB='/c/Users/sangoku/Documents/Gaia-Opal-Work'
PY='D:/Gaia/.venv/Scripts/python.exe'
cd "$WB"
"$PY" scripts/sign_gaia_exe.py 2>&1
ls -lh "dist/Gaia-Opal-10.0.0-opal-gaiafinal/"*signed* 2>&1