@echo off
chcp 65001 >nul
REM Gaia-Opal v1.2.0-opal — checklist automatisee (gate A)
REM Voir docs/CHECKLIST-V1.2.0-WINDOWS.md pour les tests manuels (reseau, cluster, mail)

set "HERE=%~dp0"
call "%HERE%scripts\gaia_real_env.bat"
set "GAIA_BASE=%HERE%"
if "%GAIA_BASE:~-1%"=="\" set "GAIA_BASE=%GAIA_BASE:~0,-1%"
set "PYTHONPATH=%HERE%;%HERE%core;%HERE%modules;%HERE%kernel;%HERE%tests"
set "GAIA_AUTOPILOT=1"
set "GAIA_NET_BACKEND=sim"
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
echo ═══════════════════════════════════════════════════════
echo   Gaia-Opal v1.2.0-opal — Checklist gate A (SIM)
echo ═══════════════════════════════════════════════════════
echo.

set "FAIL=0"

echo [1/4] Phase correction (6 phases)...
"%PY%" scripts\phase_correction_runner.py --all
if errorlevel 1 set "FAIL=1"
echo.

echo [2/4] Benchmark fonctionnel (26 features)...
"%PY%" scripts\bench_features.py
if errorlevel 1 set "FAIL=1"
echo.

echo [3/4] Tests GUI smoke (24 panneaux)...
"%PY%" -m pytest tests\test_apps_smoke.py -q --tb=line
if errorlevel 1 set "FAIL=1"
echo.

echo [4/4] Relecture conventions...
"%PY%" scripts\review_loop.py
if errorlevel 1 set "FAIL=1"
echo.

echo ═══════════════════════════════════════════════════════
if "%FAIL%"=="0" (
    echo [OK] Gate A checklist v1.2.0 — automatise PASS
    echo.
    echo Prochaines etapes manuelles ^(docs/CHECKLIST-V1.2.0-WINDOWS.md^) :
    echo   - Section 2 : UI mode simple v2 + expert 24 modules
    echo   - Section 4 : Module Reseau materiel
    echo   - Section 5 : Cluster Mini-PC RJ45
    echo   - Section 6 : Courriel Graph M365
    echo.
    echo Noter le resultat dans TEST_LOG.md
    echo Tag : v1.2.0-opal ^(gate A validee^)
) else (
    echo [ECHEC] Corriger les erreurs ci-dessus avant validation
)
echo ═══════════════════════════════════════════════════════
pause
exit /b %FAIL%
