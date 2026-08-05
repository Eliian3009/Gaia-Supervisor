@echo off
chcp 65001 >nul
REM Boucle phase : review + benchmark + tests (v1.1.1 → v2.0)
set "HERE=%~dp0"
cd /d "%HERE%"
call "%HERE%scripts\gaia_real_env.bat"
set "PYTHONPATH=%HERE%;%HERE%core;%HERE%modules;%HERE%kernel;%HERE%tests"
set "GAIA_BASE=%HERE%"

set "VENV_PY=D:\Gaia\.venv\Scripts\python.exe"
set "LOCAL_PY=%HERE%.venv\Scripts\python.exe"
if exist "%VENV_PY%" (set "PY=%VENV_PY%" & goto :run)
if exist "%LOCAL_PY%" (set "PY=%LOCAL_PY%" & goto :run)
where python >nul 2>&1 && (set "PY=python" & goto :run)
echo Python introuvable.
pause
exit /b 1

:run
"%PY%" scripts\phase_loop.py --phase all
pause
exit /b %ERRORLEVEL%
