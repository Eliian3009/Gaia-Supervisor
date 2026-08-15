@echo off
chcp 65001 >nul
REM LEGACY — API web :8001 (opt-in GAIA_ALLOW_WEB=1)
set "HERE=%~dp0..\.."
call "%HERE%\scripts\launchers\_common.bat" || (pause & exit /b 1)
echo [Gaia] Mode web legacy — preferez Lancer-GaiaOpal.bat
set "GAIA_ALLOW_WEB=1"
cd /d "%HERE%"
"%PY%" supervisor.py
exit /b %ERRORLEVEL%
