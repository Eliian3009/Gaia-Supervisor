@echo off
chcp 65001 >nul
set "HERE=%~dp0..\.."
set "PAGE=%HERE%\docs\presentation\interfaces.html"
if not exist "%PAGE%" (
    echo [Gaia] Fichier introuvable : %PAGE%
    pause
    exit /b 1
)
start "" "%PAGE%"
exit /b 0
