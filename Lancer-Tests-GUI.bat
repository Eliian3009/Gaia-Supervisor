@echo off
chcp 65001 >nul
REM Gaia-OS / Gaia-Opal — tests GUI (21 panneaux PyQt6)
REM Nécessite PyQt6. Skip auto si absent (CI Linux).
REM Forcer le skip : set GAIA_SKIP_GUI_TESTS=1

set "HERE=%~dp0"
call "%HERE%scripts\gaia_real_env.bat"
set "GAIA_BASE=%HERE%"
if "%GAIA_BASE:~-1%"=="\" set "GAIA_BASE=%GAIA_BASE:~0,-1%"
set "PYTHONPATH=%HERE%;%HERE%core;%HERE%modules;%HERE%kernel;%HERE%tests"
set "QT_QPA_PLATFORM=offscreen"

cd /d "%HERE%"

set "VENV_PY=D:\Gaia\.venv\Scripts\python.exe"
set "LOCAL_PY=%HERE%.venv\Scripts\python.exe"

if exist "%VENV_PY%" (
    set "PY=%VENV_PY%"
    goto :run
)
if exist "%LOCAL_PY%" (
    set "PY=%LOCAL_PY%"
    goto :run
)
where python >nul 2>&1
if %errorlevel%==0 (
    set "PY=python"
    goto :run
)

echo [Gaia] Python introuvable — installez D:\Gaia\.venv ou .venv local.
pause
exit /b 1

:run
echo ═══ Gaia-Opal — tests GUI (test_apps_smoke.py) ═══
echo GAIA_BASE=%GAIA_BASE%
echo.

"%PY%" -m pytest tests/test_apps_smoke.py -v --tb=short
set "RC=%ERRORLEVEL%"

echo.
echo ═══ Gaia-OS — selftest noyau (kernel.selftest) ═══
"%PY%" -m kernel.selftest
set "RC2=%ERRORLEVEL%"

if %RC%==0 (
    echo.
    echo [OK] Tests GUI PASS
) else (
    echo.
    echo [ECHEC] code %RC% — vérifiez PyQt6: pip install PyQt6
)
if %RC2%==0 (
    echo [OK] Selftest noyau PASS
) else (
    echo [ECHEC] selftest noyau code %RC2%
)
if not %RC%==0 exit /b %RC%
pause
exit /b %RC2%
