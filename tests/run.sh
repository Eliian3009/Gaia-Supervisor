#!/usr/bin/env bash
# run.sh — 1 commande : build + run + rapport de la suite unitaire Gaia-Supervisor.
# Usage : bash tests/run.sh
set -euo pipefail
PROJ="$(cd "$(dirname "$0")/.." && pwd)"
DPROJ="$(cygpath -w "$PROJ")"
DGAIA="$(cygpath -w "/d/Gaia")"
IMAGE="gaia-supervisor-tests:latest"

echo "== [run.sh] build image =="
docker build -t "$IMAGE" -f "$DPROJ\\tests\\Dockerfile" "$DPROJ\\tests"

echo "== [run.sh] tests =="
docker run --rm -v "$DPROJ:/app" -v "$DGAIA:/gaia" \
  -e GAIA_MODELS=/gaia/models -e GAIA_FACES=/gaia/faces -e GAIA_ROOT=/gaia "$IMAGE"

echo "== [run.sh] rapport =="
cat "$DPROJ\\tests\\last_unit.json"
echo
echo "== [run.sh] consulte 08-Tests/INDEX-Tests.md pour consigner le run =="
