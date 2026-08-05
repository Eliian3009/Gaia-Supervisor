@echo off
chcp 65001 >nul
REM Gaia-OS — boucle benchmark + relecture complète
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
echo ═══ Gaia-Opal — benchmark_loop ═══
"%PY%" scripts\benchmark_loop.py
set "RC=%ERRORLEVEL%"
echo.
echo Rapport : BENCHMARK-BOUCLE-latest.md
echo Relecture : REVIEW-BOUCLE-latest.md
if %RC%==0 (echo [OK]) else (echo [ECHEC] code %RC%)
pause
exit /b %RC%
