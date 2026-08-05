@echo off
chcp 65001 >nul
REM Gaia-Opal — audit réorganisation assisté par agents
set "HERE=%~dp0"
set "GAIA_BASE=%HERE%"
if "%GAIA_BASE:~-1%"=="\" set "GAIA_BASE=%GAIA_BASE:~0,-1%"
set "PYTHONPATH=%HERE%;%HERE%core;%HERE%modules;%HERE%kernel;%HERE%tests"
set "GAIA_AUTOPILOT=1"
set "GAIA_CRG_BACKEND=real"
set "GAIA_OPENSHIP_BACKEND=real"
set "GAIA_RUVIEW_BACKEND=real"
set "GAIA_WORLDMONITOR_BACKEND=real"
set "QT_QPA_PLATFORM=offscreen"

cd /d "%HERE%"

set "VENV_PY=D:\Gaia\.venv\Scripts\python.exe"
set "LOCAL_PY=%HERE%.venv\Scripts\python.exe"

if exist "%VENV_PY%" (set "PY=%VENV_PY%" & goto :run)
if exist "%LOCAL_PY%" (set "PY=%LOCAL_PY%" & goto :run)
where python >nul 2>&1 && (set "PY=python" & goto :run)

echo [Gaia] Python introuvable.
pause
exit /b 1

:run
echo ═══ Gaia-Opal — agent_reorg_audit ═══
"%PY%" scripts\agent_reorg_audit.py
set "RC=%ERRORLEVEL%"
echo.
echo Manifest : config\gaia_apps_manifest.json
echo Rapport  : AGENT-REORG-latest.md
if %RC%==0 (echo [OK]) else (echo [ECHEC] code %RC%)
pause
exit /b %RC%
