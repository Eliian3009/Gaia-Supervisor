@echo off
chcp 65001 >nul
REM Gaia-Opal — vérifie mode 100%% réel sur CE PC (Wi-Fi/BT windows, pas SIM)
set "HERE=%~dp0"
call "%HERE%scripts\gaia_real_env.bat"
set "GAIA_BASE=%HERE%"
if "%GAIA_BASE:~-1%"=="\" set "GAIA_BASE=%GAIA_BASE:~0,-1%"
set "PYTHONPATH=%HERE%;%HERE%core;%HERE%modules;%HERE%kernel;%HERE%tests"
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
echo ═══ Gaia-Opal — verify_real_pc ═══
"%PY%" scripts\verify_real_pc.py
set "RC=%ERRORLEVEL%"
pause
exit /b %RC%
