#!/usr/bin/env bash
# Lance la suite unitaire Gaia-Supervisor dans Docker (isolé du venv Hermes).
# Usage : bash tests/docker-test.sh
set -euo pipefail

PROJ="$(cd "$(dirname "$0")/.." && pwd)"
# Docker Desktop (Windows) exige des chemins natifs C:\... (pas /c/... MSYS,
# ni //c/... qui échoue en build context). cygpath -w traduit proprement.
DPROJ="$(cygpath -w "$PROJ")"
DGAIA="$(cygpath -w "/d/Gaia")"
IMAGE="gaia-supervisor-tests:latest"

echo "== Build image (context: $DPROJ\\tests) =="
docker build -t "$IMAGE" -f "$DPROJ\\tests\\Dockerfile" "$DPROJ\\tests"

echo "== Run tests (montage code + poids D:\Gaia) =="
# D:\Gaia -> /gaia (poids face_engine). Pas de caméra nécessaire.
docker run --rm \
  -v "$DPROJ:/app" \
  -v "$DGAIA:/gaia" \
  -e GAIA_MODELS=/gaia/models \
  -e GAIA_FACES=/gaia/faces \
  "$IMAGE"

echo "== Rapport =="
cat "$DPROJ\\tests\\last_unit.json"
