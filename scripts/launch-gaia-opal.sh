#!/usr/bin/env bash
cd /workspace || exit 1
export QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-xcb}"
export GAIA_NET_BACKEND="${GAIA_NET_BACKEND:-sim}"
export DISPLAY="${DISPLAY:-:1}"
exec python3 gaia_opal.py
