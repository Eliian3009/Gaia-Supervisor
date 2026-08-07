@echo off
chcp 65001 >nul
REM Ga-ia — Installateur complet (prérequis + configuration)
REM Installe : Python 3.11, dépendances, Ollama, FFmpeg, GAIA_BASE, raccourcis

set "HERE=%~dp0"
if "%HERE:~-1%"=="\" set "HERE=%HERE:~0,-1%"

echo.
echo  ╔══════════════════════════════════════════╗
for /f "usebackq delims=" %%V in ("%REPO%\VERSION") do set "GAIA_VER=%%V"
if not defined GAIA_VER set "GAIA_VER=1.2.0-opal"
echo  ║   Ga-ia — Installation v%GAIA_VER%          ║
echo  ╚══════════════════════════════════════════╝
echo.

REM Remonter a la racine du depot si lance depuis installer\
if exist "%HERE%\..\gaia_opal.py" (
    set "REPO=%HERE%\.."
) else if exist "%HERE%\gaia_opal.py" (
    set "REPO=%HERE%"
) else (
    set "REPO=%HERE%\.."
)

cd /d "%REPO%"

powershell -NoProfile -ExecutionPolicy Bypass -File "%REPO%\installer\Setup-Gaia.ps1" -RepoRoot "%REPO%" %*
set "RC=%ERRORLEVEL%"

if %RC% neq 0 (
    echo.
    echo [Ga-ia] Installation incomplete — code %RC%
    pause
    exit /b %RC%
)

echo.
echo [Ga-ia] Installation terminee. Appuyez sur une touche pour lancer Ga-ia...
pause >nul

if exist "%REPO%\Lancer-GaiaOpal-Avec-Ollama.bat" (
    call "%REPO%\Lancer-GaiaOpal-Avec-Ollama.bat"
) else if exist "%REPO%\Lancer-GaiaOpal.bat" (
    call "%REPO%\Lancer-GaiaOpal.bat"
)

exit /b 0
