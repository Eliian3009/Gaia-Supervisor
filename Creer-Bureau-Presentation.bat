@echo off
chcp 65001 >nul
REM One-clic : pose la présentation Gaia-Opal sur le Bureau Windows
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Install-DesktopPresentation.ps1"
if errorlevel 1 (
    echo Echec creation raccourcis presentation.
    pause
    exit /b 1
)
echo.
echo OK — regarde ton Bureau : Gaia-Opal — Interfaces 21 modules
pause
exit /b 0
