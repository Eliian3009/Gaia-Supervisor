@echo off
chcp 65001 >nul
REM LEGACY — API web locale :8001 (opt-in). Préférer Lancer-GaiaOpal.bat
echo [Gaia] Mode web legacy — Gaia-Opal natif recommande : Lancer-GaiaOpal.bat
set "GAIA_ALLOW_WEB=1"
set "GAIA_BASE=%~dp0"
if "%GAIA_BASE:~-1%"=="\" set "GAIA_BASE=%GAIA_BASE:~0,-1%"
cd /d "%GAIA_BASE%"
powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -Command "cd '%GAIA_BASE%'; $env:GAIA_ALLOW_WEB='1'; python supervisor.py"
