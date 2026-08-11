@echo off
chcp 65001 >nul
REM Ouvre les 5 concepts interface unifiée (page lisible, police grande)
set "HERE=%~dp0"
set "PAGE=%HERE%docs\presentation\alternatives-unifiees\lire.html"
if not exist "%PAGE%" (
    echo [Gaia] Generation des presentations...
    python scripts\build_ui_unifiee_presentations.py
    if errorlevel 1 (
        echo [Gaia] Echec generation. Verifiez Python.
        pause
        exit /b 1
    )
)
if not exist "%PAGE%" (
    echo [Gaia] Fichier introuvable : %PAGE%
    pause
    exit /b 1
)
start "" "%PAGE%"
echo [Gaia] Ouvert : %PAGE%
exit /b 0
