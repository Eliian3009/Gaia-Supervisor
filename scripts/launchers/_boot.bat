@echo off
REM Boot unique Gaia-Opal : gaia_opal_run.py -> os.py native -> gaia_opal.py
REM Prérequis : HERE = racine du dépôt
REM Option : GAIA_OPAL_CONSOLE=1 (fenêtre visible, pas de start / pythonw)
if not defined HERE (
    echo [Gaia] _boot.bat : HERE non defini
    exit /b 1
)
call "%HERE%\scripts\launchers\_common.bat" || exit /b 1
cd /d "%HERE%"

if "%GAIA_SKIP_OLLAMA%"=="1" goto :skip_ollama
powershell -NoProfile -ExecutionPolicy Bypass -Command "try { Invoke-WebRequest -Uri 'http://127.0.0.1:11434/api/tags' -UseBasicParsing -TimeoutSec 2 | Out-Null; exit 0 } catch { exit 1 }" >nul 2>&1
if errorlevel 1 echo [Gaia] Ollama local down — lance Lancer-GaiaOpal-Avec-Ollama.bat
:skip_ollama

if "%GAIA_OPAL_CONSOLE%"=="1" (
    "%PY%" "%HERE%gaia_opal_run.py" %*
    exit /b %ERRORLEVEL%
)

set "PYW=%GAIA_BASE%\.venv\Scripts\pythonw-gaia.exe"
if not exist "%PYW%" set "PYW=%HERE%\.venv\Scripts\pythonw-gaia.exe"
if not exist "%PYW%" set "PYW=%GAIA_BASE%\.venv\Scripts\pythonw.exe"
if not exist "%PYW%" set "PYW=%HERE%\.venv\Scripts\pythonw.exe"
if exist "%PYW%" (
    start "" "%PYW%" "%HERE%gaia_opal_run.py" %*
    exit /b 0
)
start "" "%PY%" "%HERE%gaia_opal_run.py" %*
exit /b 0
