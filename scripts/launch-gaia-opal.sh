#!/usr/bin/env bash
# Boot unique Linux / Omarchy : gaia_opal_run.py → os.py native → gaia_opal.py
#
# Ne force PAS DISPLAY, QT_QPA_PLATFORM ni GAIA_NET_BACKEND :
# un bureau Omarchy (Wayland ou X11) doit choisir Qt tout seul.
# Headless / CI : exporter QT_QPA_PLATFORM=offscreen avant d'appeler ce script.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
export GAIA_BASE="${GAIA_BASE:-$ROOT}"

if [[ -x "$ROOT/.venv/bin/python" ]]; then
  exec "$ROOT/.venv/bin/python" gaia_opal_run.py "$@"
fi
if [[ -x "$GAIA_BASE/.venv/bin/python" ]]; then
  exec "$GAIA_BASE/.venv/bin/python" gaia_opal_run.py "$@"
fi
exec python3 gaia_opal_run.py "$@"
