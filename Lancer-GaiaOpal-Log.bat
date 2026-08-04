@echo off
chcp 65001 >nul
REM =====================================================================
REM Gaia-Opal — Lanceur AVEC LOG (erreurs + actions utilisateur)
REM Cree logs/gaia-opal-YYYYMMDD-HHMMSS.log (stdout+stderr)
REM et logs/actions-YYYYMMDD.log (chaque action, si GAIA_ACTION_LOG=1)
REM Norme: aucun chemin en dur -> HERE = dossier du .bat (racine repo).
REM =====================================================================
set "HERE=%~dp0"
set "GAIA_BASE=%HERE%"
if "%GAIA_BASE:~-1%"=="\" set "GAIA_BASE=%GAIA_BASE:~0,-1%"

cd /d "%HERE%"

REM --- Logs ---
if not exist "%HERE%logs" mkdir "%HERE%logs"
for /f "tokens=1-3 delims=/ " %%a in ('echo %date%') do set "D=%%c%%a%%b"
for /f "tokens=1-2 delims=:." %%a in ("%time: =0%") do set "T=%%a%%b"
set "LOG=%HERE%logs\gaia-opal-%D%-%T%.log"

REM --- Activation du journal d'actions ---
set "GAIA_ACTION_LOG=1"

REM --- Ollama check (optionnel) ---
if "%GAIA_SKIP_OLLAMA%"=="1" goto :skip_ollama
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "try { $r=Invoke-WebRequest -Uri 'http://127.0.0.1:11434/api/tags' -UseBasicParsing -TimeoutSec 2; exit 0 } catch { exit 1 }" >nul 2>&1
if errorlevel 1 (
  echo [Gaia] Ollama local down — lance Lancer-GaiaOpal-Avec-Ollama.bat
)
:skip_ollama

REM --- Python: venv local du repo en priorite (pas D:\Gaia en dur) ---
set "LOCAL_PYW=%HERE%.venv\Scripts\pythonw.exe"
set "LOCAL_PY=%HERE%.venv\Scripts\python.exe"

if exist "%LOCAL_PYW%" (
    start "" "%LOCAL_PYW%" "%HERE%os.py" native >> "%LOG%" 2>&1
    goto :done
)
if exist "%LOCAL_PY%" (
    start "" "%LOCAL_PY%" "%HERE%os.py" native >> "%LOG%" 2>&1
    goto :done
)
where pythonw >nul 2>&1
if %errorlevel%==0 (
    start "" pythonw "%HERE%os.py" native >> "%LOG%" 2>&1
    goto :done
)
where python >nul 2>&1
if %errorlevel%==0 (
    start "" python "%HERE%os.py" native >> "%LOG%" 2>&1
    goto :done
)

echo Gaia-Opal: Python introuvable. Cree un .venv ou ajoute python au PATH.
echo Voir %LOG%
pause
exit /b 1

:done
echo Gaia-Opal demarre. Log: %LOG%
echo Actions tracees dans: %HERE%logs\actions-%D%.log
exit /b 0
