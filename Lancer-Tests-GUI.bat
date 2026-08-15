@echo off
chcp 65001 >nul
REM Gaia-Opal — tests GUI smoke (gate publication)
set "HERE=%~dp0"
call "%HERE%scripts\launchers\_common.bat" || exit /b 1
set "QT_QPA_PLATFORM=offscreen"
set "GAIA_SIM=1"
set "GAIA_GUI_SHOTS=1"
cd /d "%HERE%"

set "TS="
for /f %%t in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd-HHmmss"') do set "TS=%%t"
if not defined TS set "TS=%RANDOM%"
if not exist "%HERE%\logs" mkdir "%HERE%\logs"
set "LOG=%HERE%\logs\tests-gui-%TS%.log"

echo ═══ Gaia-Opal — Tests GUI — %TS% ═══
(
  echo GAIA_BASE=%GAIA_BASE%
  echo PY=%PY%
  "%PY%" -m pytest tests\gui\test_smoke_ui.py tests\test_apps_smoke.py tests\test_ui_skin.py -v --tb=short
) > "%LOG%" 2>&1
set "RC=%ERRORLEVEL%"
type "%LOG%"
if %RC%==0 (echo [OK] journal : %LOG%) else (echo [ECHEC] code %RC% — %LOG%)
exit /b %RC%
