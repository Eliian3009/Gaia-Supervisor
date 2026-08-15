@echo off
chcp 65001 >nul
REM Gaia-Opal — lanceur principal (boot os.py native)
set "HERE=%~dp0"
call "%HERE%scripts\launchers\_common.bat" || (pause & exit /b 1)
set "GAIA_NATIVE=gaia_opal.py"
set "GAIA_OLLAMA_BASE=http://127.0.0.1:11434"
cd /d "%HERE%"

if "%GAIA_SKIP_OLLAMA%"=="1" goto :skip_ollama
powershell -NoProfile -ExecutionPolicy Bypass -Command "try { Invoke-WebRequest -Uri 'http://127.0.0.1:11434/api/tags' -UseBasicParsing -TimeoutSec 2 | Out-Null; exit 0 } catch { exit 1 }" >nul 2>&1
if errorlevel 1 echo [Gaia] Ollama local down — lance Lancer-GaiaOpal-Avec-Ollama.bat
:skip_ollama

set "PYW=%GAIA_BASE%\.venv\Scripts\pythonw.exe"
if not exist "%PYW%" set "PYW=%HERE%\.venv\Scripts\pythonw.exe"
if exist "%PYW%" (
    start "" "%PYW%" "%HERE%os.py" native
    exit /b 0
)

start "" "%PY%" "%HERE%os.py" native
exit /b 0
