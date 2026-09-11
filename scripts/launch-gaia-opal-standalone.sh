#!/usr/bin/env bash
# Équivalent Linux / Omarchy de Lancer-GaiaOpal-Standalone.bat
# Mesh coupé, Ollama local — nœud isolé (dev ou machine unique).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
export GAIA_STANDALONE=1
export GAIA_MESH_DISABLED=1
export GAIA_OLLAMA_HOST="${GAIA_OLLAMA_HOST:-127.0.0.1}"
exec "$ROOT/scripts/launch-gaia-opal.sh" "$@"
