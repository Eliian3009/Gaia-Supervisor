#!/bin/bash
# V1600 — Build Gaia-Opal full (clean + PyInstaller .spec + sign)
set -uo pipefail

WB='/c/Users/USER/Documents/Gaia-Opal-Work'
PY='%GAIA_BASE%\.venv/Scripts/python.exe'
cd "$WB"

echo "=== V1600 Build (clean+spec) ==="

# Clean old builds/dist
rm -rf build build-V1600 "dist/Gaia-Opal-10.0.0-opal-gaiafinal" "dist/Gaia-Opal-1.4.0-opal" "dist/Gaia-Opal-3.0.0-opal-final" "dist/Gaia-Opal-V1600"

"$PY" -c "import PyQt6,numpy,psutil; print('deps OK')" 2>&1 | tail -1
"$PY" -m PyInstaller build_opal.spec 2>&1 | tail -8

echo "=== dist contents ==="
ls -lh "$WB/dist/" 2>&1 | grep Gaia