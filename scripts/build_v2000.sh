#!/bin/bash
# V2000 — Package Gaia-Opal (one-folder → zip → bureau installer)
set -uo pipefail
WB='/c/Users/USER/Documents/Gaia-Opal-Work'
PY='%GAIA_BASE%\.venv/Scripts/python.exe'
cd "$WB"

echo "=== V2000 Package (one-folder → zip Bureau) ==="
# Sign first
"$PY" scripts/sign_gaia_exe.py --in "dist/Gaia-Opal-10.0.0-opal-gaiafinal/Gaia-Opal-10.0.0-opal-gaiafinal.exe" --out "Desktop/Gaia-Opal-Dist.zip" 2>&1 | tail -3 || true

# Zip dist + signed EXE (one-folder, includes _internal)
rm -f "$WB/dist/Gaia-Opal-V2000.zip"
cd "$WB/dist/Gaia-Opal-10.0.0-opal-gaiafinal"
"$PY" -m zipfile -c "$WB/dist/Gaia-Opal-V2000.zip" . 2>&1 | tail -2
ls -lh "$WB/dist/Gaia-Opal-V2000.zip" 2>&1

# Deploy signed EXE to Desktop
cp "$WB/dist/Gaia-Opal-10.0.0-opal-gaiafinal/Gaia-Opal-10.0.0-opal-gaiafinal-signed.exe" "$USERPROFILE/Desktop/Gaia-Opal-Launcher.exe" 2>&1
# Copy dist folder (one-folder) beside EXE on Bureau — _internal needs to be beside
mkdir -p "$USERPROFILE/Desktop/Gaia-Opal-dist"
cp -r "$WB/dist/Gaia-Opal-10.0.0-opal-gaiafinal/"* "$USERPROFILE/Desktop/Gaia-Opal-dist/" 2>&1
echo "=== Bureau ==="
ls -lh "$USERPROFILE/Desktop/Gaia-Opal-Launcher.exe" "$USERPROFILE/Desktop/Gaia-Opal-dist/"* 2>&1
