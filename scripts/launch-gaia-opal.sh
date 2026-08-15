#!/usr/bin/env bash
# Boot unique Linux : gaia_opal_run.py -> os.py native -> gaia_opal.py
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
export QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-xcb}"
export GAIA_NET_BACKEND="${GAIA_NET_BACKEND:-sim}"
export DISPLAY="${DISPLAY:-:1}"
export GAIA_BASE="${GAIA_BASE:-$ROOT}"
if [[ -x "$GAIA_BASE/.venv/bin/python" ]]; then
  exec "$GAIA_BASE/.venv/bin/python" gaia_opal_run.py "$@"
fi
exec python3 gaia_opal_run.py "$@"
