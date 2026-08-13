@echo off
chcp 65001 >nul
REM Ouvre la présentation complète des 21 modules (index + logique utilisateur)
set "HERE=%~dp0"
set "PAGE=%HERE%docs\presentation\index.html"
if not exist "%PAGE%" (
    echo [Gaia] Fichier introuvable : %PAGE%
    pause
    exit /b 1
)
start "" "%PAGE%"
exit /b 0
