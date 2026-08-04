@echo off
chcp 65001 >nul
REM Gaia-OS / Gaia-Opal — lanceur native (pas de serveur web)
set "HERE=%~dp0"
set "GAIA_BASE=%HERE%"
if "%GAIA_BASE:~-1%"=="\" set "GAIA_BASE=%GAIA_BASE:~0,-1%"
set "GAIA_NATIVE=gaia_opal.py"
set "GAIA_OLLAMA_BASE=http://127.0.0.1:11434"

cd /d "%HERE%"

if not exist "%HERE%logs" mkdir "%HERE%logs" >nul 2>&1
set "GAIA_NATIVE_LOG=%HERE%logs\opal_native.log"
echo [%DATE% %TIME%] Lancer-GaiaOpal.bat start>> "%HERE%logs\opal_boot.log"

REM Optionnel: GAIA_SKIP_OLLAMA=1 pour ignorer le check
if "%GAIA_SKIP_OLLAMA%"=="1" goto :skip_ollama
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "try { $r=Invoke-WebRequest -Uri 'http://127.0.0.1:11434/api/tags' -UseBasicParsing -TimeoutSec 2; exit 0 } catch { exit 1 }" >nul 2>&1
if errorlevel 1 (
  echo [Gaia] Ollama local down — lance Lancer-GaiaOpal-Avec-Ollama.bat
)
:skip_ollama

set "VENV_PYW=D:\Gaia\.venv\Scripts\pythonw.exe"
set "VENV_PY=D:\Gaia\.venv\Scripts\python.exe"
set "LOCAL_PYW=%HERE%.venv\Scripts\pythonw.exe"
set "LOCAL_PY=%HERE%.venv\Scripts\python.exe"

REM Prefer os.py native (boot kernel + Opal) via pythonw pour pas de console
if exist "%VENV_PYW%" (
    echo [%DATE% %TIME%] using %VENV_PYW%>> "%HERE%logs\opal_boot.log"
    start "" "%VENV_PYW%" "%HERE%os.py" native
    exit /b 0
)
if exist "%LOCAL_PYW%" (
    echo [%DATE% %TIME%] using %LOCAL_PYW%>> "%HERE%logs\opal_boot.log"
    start "" "%LOCAL_PYW%" "%HERE%os.py" native
    exit /b 0
)
if exist "%VENV_PY%" (
    echo [%DATE% %TIME%] using %VENV_PY%>> "%HERE%logs\opal_boot.log"
    start "" "%VENV_PY%" "%HERE%os.py" native
    exit /b 0
)
if exist "%LOCAL_PY%" (
    echo [%DATE% %TIME%] using %LOCAL_PY%>> "%HERE%logs\opal_boot.log"
    start "" "%LOCAL_PY%" "%HERE%os.py" native
    exit /b 0
)

where pythonw >nul 2>&1
if %errorlevel%==0 (
    echo [%DATE% %TIME%] using PATH pythonw>> "%HERE%logs\opal_boot.log"
    start "" pythonw "%HERE%os.py" native
    exit /b 0
)
where python >nul 2>&1
if %errorlevel%==0 (
    echo [%DATE% %TIME%] using PATH python>> "%HERE%logs\opal_boot.log"
    start "" python "%HERE%os.py" native
    exit /b 0
)

echo Gaia-OS: Python introuvable.
echo Installe D:\Gaia\.venv ou ajoute python au PATH.
echo [%DATE% %TIME%] FAIL python introuvable>> "%HERE%logs\opal_boot.log"
pause
exit /b 1
