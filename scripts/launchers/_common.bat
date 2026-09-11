@echo off
REM scripts/launchers/_common.bat — env + résolution Python (aucun chemin en dur)
REM Prérequis : variable HERE = racine du dépôt (définie par l'appelant)
if not defined HERE (
    echo [Gaia] _common.bat : HERE non defini
    exit /b 1
)
if "%HERE:~-1%"=="\" set "HERE=%HERE:~0,-1%"

call "%HERE%\scripts\gaia_real_env.bat" >nul 2>&1

set "PYTHONPATH=%HERE%;%HERE%\core;%HERE%\modules;%HERE%\kernel;%HERE%\tests"

REM GAIA_BASE : env > config\gaia.json["base"] > gaia.json["base"] > HERE
set "CFG_BASE="
if exist "%HERE%\config\gaia.json" (
    for /f "usebackq delims=" %%b in (`powershell -NoProfile -Command "try { $j = Get-Content -Raw -LiteralPath '%HERE%\config\gaia.json' | ConvertFrom-Json; if ($j.base) { Write-Output $j.base } } catch {}" 2^>nul`) do set "CFG_BASE=%%b"
)
if not defined CFG_BASE if exist "%HERE%\gaia.json" (
    for /f "usebackq delims=" %%b in (`powershell -NoProfile -Command "try { $j = Get-Content -Raw -LiteralPath '%HERE%\gaia.json' | ConvertFrom-Json; if ($j.base) { Write-Output $j.base } } catch {}" 2^>nul`) do set "CFG_BASE=%%b"
)
if not defined GAIA_BASE (
    if defined CFG_BASE (set "GAIA_BASE=%CFG_BASE%") else (set "GAIA_BASE=%HERE%")
)

set "PY="
if exist "%GAIA_BASE%\.venv\Scripts\python.exe" set "PY=%GAIA_BASE%\.venv\Scripts\python.exe"
if not defined PY if exist "%HERE%\.venv\Scripts\python.exe" set "PY=%HERE%\.venv\Scripts\python.exe"
if not defined PY (
    where python >nul 2>&1 && set "PY=python"
)
if not defined PY (
    echo [Gaia] Python introuvable — creez %GAIA_BASE%\.venv ou ajoutez python au PATH.
    exit /b 1
)
REM Copie CPython réel → python-gaia.exe (évite venvlauncher → Program Files)
if exist "%PY%" (
    "%PY%" -c "import sys; from pathlib import Path; sys.path.insert(0, r'%HERE%'); from core.opal_boot import ensure_spawn_python; ensure_spawn_python(Path(r'%GAIA_BASE%') / '.venv')" >nul 2>&1
)
if exist "%GAIA_BASE%\.venv\Scripts\python-gaia.exe" set "PY=%GAIA_BASE%\.venv\Scripts\python-gaia.exe"
if not exist "%GAIA_BASE%\.venv\Scripts\python-gaia.exe" if exist "%HERE%\.venv\Scripts\python-gaia.exe" set "PY=%HERE%\.venv\Scripts\python-gaia.exe"
exit /b 0
