@echo off
chcp 65001 >nul
REM Gaia-OS / Gaia-Opal — lanceur native SANS serveur :8001
set "HERE=%~dp0"
set "GAIA_BASE=%HERE%"
if "%GAIA_BASE:~-1%"=="\" set "GAIA_BASE=%GAIA_BASE:~0,-1%"
set "GAIA_NATIVE=gaia_opal.py"
REM Ne force pas le SIM si on est sur Mini-PC Windows réel
if defined GAIA_NET_BACKEND goto :have_net
set "GAIA_NET_BACKEND="
:have_net

cd /d "%HERE%"

REM Optionnel: GAIA_SKIP_OLLAMA=1 pour ignorer le check rapide
if "%GAIA_SKIP_OLLAMA%"=="1" goto :skip_ollama
REM Check silencieux 2s — si down, hint (pas de blocage du lancement)
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "try { $r=Invoke-WebRequest -Uri 'http://127.0.0.1:11434/api/tags' -UseBasicParsing -TimeoutSec 2; exit 0 } catch { exit 1 }" >nul 2>&1
if errorlevel 1 (
  echo [Gaia] Ollama down sur :11434 — omniroute/tick ~1s de lag.
  echo        Lance Ensure-Ollama.ps1 -Warm   ou   Lancer-GaiaOpal-Avec-Ollama.bat
)
:skip_ollama

set "VENV_PYW=D:\Gaia\.venv\Scripts\pythonw.exe"
set "VENV_PY=D:\Gaia\.venv\Scripts\python.exe"
set "LOCAL_PYW=%HERE%.venv\Scripts\pythonw.exe"
set "LOCAL_PY=%HERE%.venv\Scripts\python.exe"

REM Prefer os.py native (boot kernel + Opal) via pythonw pour pas de console
if exist "%VENV_PYW%" (
    start "" "%VENV_PYW%" "%HERE%os.py" native
    exit /b 0
)
if exist "%LOCAL_PYW%" (
    start "" "%LOCAL_PYW%" "%HERE%os.py" native
    exit /b 0
)
if exist "%VENV_PY%" (
    start "" "%VENV_PY%" "%HERE%os.py" native
    exit /b 0
)
if exist "%LOCAL_PY%" (
    start "" "%LOCAL_PY%" "%HERE%os.py" native
    exit /b 0
)

where pythonw >nul 2>&1
if %errorlevel%==0 (
    start "" pythonw "%HERE%os.py" native
    exit /b 0
)
where python >nul 2>&1
if %errorlevel%==0 (
    start "" python "%HERE%os.py" native
    exit /b 0
)

echo Gaia-OS: Python introuvable.
echo Installe D:\Gaia\.venv ou ajoute python au PATH.
pause
exit /b 1
