@echo off
chcp 65001 >nul
title Gaia-Opal Launcher

echo.
echo ==========================================
echo    Gaia-Opal - Lanceur Python Direct
echo ==========================================
echo.

REM Chemins (adapter si necessaire)
set GAIA_ROOT=D:\Gaia
set REPO_ROOT=C:\Users\sangoku\Documents\Gaia-Vault\03-Projects\Gaia-Supervisor
set VENV_PYTHON=%GAIA_ROOT%\.venv\Scripts\python.exe

REM Verifications
if not exist "%VENV_PYTHON%" (
    echo [ERREUR] Venv introuvable: %VENV_PYTHON%
    echo Installe le venv: python -m venv %GAIA_ROOT%\venv
    pause
    exit /b 1
)

if not exist "%REPO_ROOT%\supervisor.py" (
    echo [ERREUR] supervisor.py introuvable dans %REPO_ROOT%
    pause
    exit /b 1
)

echo [INFO] Lancement serveur local (:8001)...
start "Gaia-Server" /min "%VENV_PYTHON%" "%REPO_ROOT%\supervisor.py"

REM Attendre que le serveur reponde
echo [INFO] Attente serveur...
:wait_server
ping -n 3 127.0.0.1 >nul
curl -s http://127.0.0.1:8001/api/devices >nul 2>&1
if errorlevel 1 (
    echo [INFO] Serveur pas encore pret...
    goto wait_server
)

echo [INFO] Serveur UP - Lancement UI Gaia-Opal...
echo.

REM Lancer l'UI (Gaia-Opal)
cd /d "%REPO_ROOT%"
"%VENV_PYTHON%" -m gaia_opal

echo.
echo [INFO] Gaia-Opal termine.
pause