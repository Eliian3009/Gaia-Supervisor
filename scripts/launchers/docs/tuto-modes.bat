@echo off
set "HERE=%~dp0..\.."
if not exist "%HERE%\docs\presentation\tuto-modes.html" (
    call "%HERE%\scripts\launchers\_common.bat" || (pause & exit /b 1)
    "%PY%" scripts\build_tuto_modes_html.py
)
start "" "%HERE%\docs\presentation\tuto-modes.html"
exit /b 0
