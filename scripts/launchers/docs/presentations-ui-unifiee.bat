@echo off
chcp 65001 >nul
set "HERE=%~dp0..\.."
set "PAGE=%HERE%\docs\presentation\alternatives-unifiees\lire.html"
if not exist "%PAGE%" (
    call "%HERE%\scripts\launchers\_common.bat" || (pause & exit /b 1)
    "%PY%" scripts\build_ui_unifiee_presentations.py
)
if not exist "%PAGE%" (
    echo [Gaia] Fichier introuvable : %PAGE%
    pause
    exit /b 1
)
start "" "%PAGE%"
exit /b 0
