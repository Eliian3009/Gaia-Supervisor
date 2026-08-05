@echo off
chcp 65001 >nul
REM Ouvre la présentation « Interfaces des 21 modules » dans le navigateur par défaut
set "HERE=%~dp0"
set "PAGE=%HERE%docs\presentation\interfaces.html"
if not exist "%PAGE%" (
    echo [Gaia] Fichier introuvable : %PAGE%
    pause
    exit /b 1
)
start "" "%PAGE%"
exit /b 0
