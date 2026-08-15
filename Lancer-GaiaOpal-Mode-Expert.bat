@echo off
chcp 65001 >nul
REM Gaia-Opal — mode EXPERT (32 modules + 5 skins)
set "HERE=%~dp0"
call "%HERE%scripts\launchers\_common.bat" || (pause & exit /b 1)
set "GAIA_FORCE_UI_MODE=expert"
cd /d "%HERE%"

if "%GAIA_SKIP_OLLAMA%"=="1" goto :skip_ollama
powershell -NoProfile -ExecutionPolicy Bypass -Command "try { Invoke-WebRequest -Uri 'http://127.0.0.1:11434/api/tags' -UseBasicParsing -TimeoutSec 2 | Out-Null; exit 0 } catch { exit 1 }" >nul 2>&1
if errorlevel 1 echo [Gaia] Ollama local down — lance Lancer-GaiaOpal-Avec-Ollama.bat
:skip_ollama

start "" "%PY%" "%HERE%gaia_opal_run.py"
exit /b 0
