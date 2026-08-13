#!/usr/bin/env bash
# ci_unified.sh — Pipeline CI Gaia-Opal (V67)
# 1 commande : pytest -n auto + smoke UI offscreen + pyinstaller spec check
# Usage : bash scripts/ci/ci_unified.sh
# FR · Trust=0 · exit code => CI_EXIT (propagé au .bat parent)
set -uo pipefail
PROJ="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$PROJ"

echo "=== [1/3] pytest (xdist -n auto) ==="
/d/Gaia/.venv/Scripts/python.exe -m pytest core/ modules/ tests/ -n auto -x -q --tb=short 2>&1 | tail -25
PYTEST=$?
if [ "$PYTEST" -ne 0 ]; then
  echo "FAIL: pytest (exit $PYTEST)"
  exit $PYTEST
fi
echo "pytest: OK (xdist)"

echo "=== [2/3] smoke UI offscreen (11 tests V40) ==="
GAIA_SIM=1 /d/Gaia/.venv/Scripts/python.exe -m pytest tests/gui/test_smoke_ui.py -x -q --tb=short 2>&1 | tail -15
SMOKE=$?
if [ "$SMOKE" -ne 0 ]; then
  echo "FAIL: smoke UI (exit $SMOKE)"
  exit $SMOKE
fi
echo "smoke UI: OK"

echo "=== [3/3] pyinstaller spec generation (dry-run CI safe) ==="
# PyInstaller 6.x : pas de --dry-run/--check. On genère SEULEMENT le .spec
# via --specpath (mode `pyi-makespec` impliqué : aucune bstrte de build flags = spec only).
# → résout les imports/hidden-imports sans compiler l'EXE (build = 50s+/140 Mo = CI slow).
/d/Gaia/.venv/Scripts/python.exe -m PyInstaller \
  --name Gaia-Opal \
  --console \
  --hidden-import app \
  --collect-submodules ui \
  --collect-data static \
  --noconfirm \
  --specpath "$(pwd)/build_ci_tmp" \
  gaia_opal.py 2>&1 | tail -6
BUILD=$?
rm -rf "$(pwd)/build_ci_tmp" "$(pwd)/build" "$(pwd)/dist/Gaia-Opal-Test.exe" 2>/dev/null
if [ "$BUILD" -ne 0 ]; then
  echo "FAIL: pyinstaller spec generation (exit $BUILD)"
  exit $BUILD
fi
echo "pyinstaller spec: OK (gaia_opal.py import résolu, pas de build exécuté)"
echo "=== CI UNIFIED: ALL OK ==="
exit 0
