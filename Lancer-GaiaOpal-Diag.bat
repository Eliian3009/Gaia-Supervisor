@echo off
chcp 65001 >nul
REM Gaia-Opal — diagnostic (console + logs gaia-opal-*.log + gaia_crash.log)
setlocal EnableDelayedExpansion
set "HERE=%~dp0"
set "GAIA_OPAL_CONSOLE=1"
set "GAIA_CRASH_DIALOG=0"
cd /d "%HERE%"
call "%HERE%scripts\launchers\_common.bat" || (pause & exit /b 1)

echo [DIAG] GAIA_BASE=%GAIA_BASE%
echo [DIAG] PY=%PY%
echo [DIAG] logs=%GAIA_BASE%\logs\

"%PY%" "%HERE%gaia_opal_run.py" %*
set "RC=!ERRORLEVEL!"

if exist "%GAIA_BASE%\logs\gaia_crash.log" (
    echo.
    echo [DIAG] ---- fin gaia_crash.log ----
    powershell -NoProfile -Command "Get-Content -Tail 25 -Encoding UTF8 '%GAIA_BASE%\logs\gaia_crash.log'"
)
echo.
echo [DIAG] rc=!RC! — Appuie sur une touche pour fermer.
pause >nul
endlocal & exit /b %RC%
