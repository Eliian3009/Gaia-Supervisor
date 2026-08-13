@echo off
chcp 65001 >nul
REM ═══════════════════════════════════════════════════════════════════
REM  Lancer-Tests-GUI.bat — Suite de smoke tests GUI Gaia-Opal (Volume 40)
REM  - Suite pytest offscreen : tests/gui/test_smoke_ui.py (fenêtre,
REM    panneaux, bascule simple/expert, add/remove, thème, arrêt propre)
REM    + tests/test_apps_smoke.py (panneaux apps, registre).
REM  - verify_opal.py --gui : vérification rapide import + fenêtre.
REM  - Journal horodaté : logs\tests-gui-<horodatage>.log
REM  - Code de sortie propagé (0 = tout vert).
REM  Venv résolu depuis gaia.json['base'] (norme : aucun chemin en dur),
REM  repli : .venv local du repo, puis python du PATH.
REM  Forcer le skip des tests PyQt6 : set GAIA_SKIP_GUI_TESTS=1
REM ═══════════════════════════════════════════════════════════════════

set "HERE=%~dp0"
if "%HERE:~-1%"=="\" set "HERE=%HERE:~0,-1%"

call "%HERE%\scripts\gaia_real_env.bat" >nul 2>&1

REM --- GAIA_BASE depuis gaia.json['base'] (installation réelle) ---
set "CFG_BASE="
for /f "usebackq delims=" %%b in (`powershell -NoProfile -Command "$j = Get-Content -Raw -LiteralPath '%HERE%\gaia.json' | ConvertFrom-Json; Write-Output $j.base" 2^>nul`) do set "CFG_BASE=%%b"
set "GAIA_BASE=%HERE%"
if defined CFG_BASE (
    if exist "%CFG_BASE%\.venv\Scripts\python.exe" set "GAIA_BASE=%CFG_BASE%"
)

REM --- Interpréteur : venv GAIA_BASE → venv local → PATH ---
set "PY="
if exist "%GAIA_BASE%\.venv\Scripts\python.exe" set "PY=%GAIA_BASE%\.venv\Scripts\python.exe"
if not defined PY if exist "%HERE%\.venv\Scripts\python.exe" set "PY=%HERE%\.venv\Scripts\python.exe"
if not defined PY (
    where python >nul 2>&1 && set "PY=python"
)
if not defined PY (
    echo [ECHEC] Python introuvable — installez un venv PyQt6 ^(ex: %GAIA_BASE%\.venv^).
    exit /b 1
)

set "PYTHONPATH=%HERE%;%HERE%\core;%HERE%\modules;%HERE%\kernel;%HERE%\tests"
set "QT_QPA_PLATFORM=offscreen"
set "GAIA_GUI_SHOTS=1"

REM --- Horodatage + journal ---
set "TS="
for /f %%t in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd-HHmmss"') do set "TS=%%t"
if not defined TS set "TS=%RANDOM%"
if not exist "%HERE%\logs" mkdir "%HERE%\logs"
set "LOG=%HERE%\logs\tests-gui-%TS%.log"

cd /d "%HERE%"

echo ═══ Gaia-Opal — Tests GUI (Volume 40) — %TS% ═══
echo GAIA_BASE=%GAIA_BASE%
echo PY=%PY%
echo Journal : %LOG%
echo.

(
    echo === Gaia-Opal - Tests GUI Volume 40 - %TS% ===
    echo GAIA_BASE=%GAIA_BASE%
    echo PY=%PY%
    echo PYTHONPATH=%PYTHONPATH%
    echo.
    echo --- Suite pytest offscreen - tests/gui + apps smoke ---
    "%PY%" -m pytest tests/gui/test_smoke_ui.py tests/test_apps_smoke.py -v --tb=short
) > "%LOG%" 2>&1
set "RC1=%ERRORLEVEL%"

(
    echo.
    echo --- verify_opal.py --gui - import + fenetre ---
    "%PY%" verify_opal.py --gui
) >> "%LOG%" 2>&1
set "RC2=%ERRORLEVEL%"

type "%LOG%"
echo.

REM --- Code de sortie global (le pire des deux étapes) ---
set "RC=0"
if not %RC1%==0 set "RC=%RC1%"
if not %RC2%==0 set "RC=%RC2%"

if %RC%==0 (
    echo [OK] Tests GUI PASS — journal : %LOG%
) else (
    echo [ECHEC] Tests GUI code %RC% — détail : %LOG%
)
exit /b %RC%
