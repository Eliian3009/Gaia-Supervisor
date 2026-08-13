@echo off
cd /d "%~dp0"
if not exist "docs\presentation\tuto-modes.html" (
  python scripts\build_tuto_modes_html.py
)
start "" "docs\presentation\tuto-modes.html"
exit /b 0
