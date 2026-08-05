@echo off
chcp 65001 >nul
REM Gaia-Opal v1.0.1 — checklist automatisee (section 3)
REM Voir docs/CHECKLIST-V1.0.1-WINDOWS.md pour les tests manuels (reseau, cluster, mail)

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
echo ═══════════════════════════════════════════════════════
echo   Gaia-Opal v1.0.1 — Checklist automatisee (section 3)
echo ═══════════════════════════════════════════════════════
echo.

set "FAIL=0"

echo [1/3] Boucle benchmark (review + bench + tests)...
"%PY%" scripts\benchmark_loop.py
if errorlevel 1 set "FAIL=1"
echo.

echo [2/3] Tests GUI (21 panneaux PyQt6)...
"%PY%" -m pytest tests\test_apps_smoke.py -q --tb=line
if errorlevel 1 set "FAIL=1"
echo.

echo [3/3] Relecture conventions...
"%PY%" scripts\review_loop.py
if errorlevel 1 set "FAIL=1"
echo.

echo ═══════════════════════════════════════════════════════
if "%FAIL%"=="0" (
    echo [OK] Section 3 checklist — automatise PASS
    echo.
    echo Prochaines etapes manuelles ^(docs/CHECKLIST-V1.0.1-WINDOWS.md^) :
    echo   - Section 2 : Lancer-GaiaOpal.bat ^(UI 3 colonnes^)
    echo   - Section 4 : Module Reseau materiel
    echo   - Section 5 : Cluster Mini-PC RJ45
    echo   - Section 6 : Courriel
    echo.
    echo Noter le resultat dans TEST_LOG.md puis tag v1.0.1-opal si tout est vert.
) else (
    echo [ECHEC] Corriger les erreurs ci-dessus avant validation v1.0.1
)
echo ═══════════════════════════════════════════════════════
pause
exit /b %FAIL%
