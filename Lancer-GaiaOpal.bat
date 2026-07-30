@echo off
chcp 65001 >nul
REM Lance Gaia-Opal (hub Ga-ia OS) sans console noire si pythonw dispo.
set "HERE=%~dp0"
set "VENV_PYW=D:\Gaia\.venv\Scripts\pythonw.exe"
set "VENV_PY=D:\Gaia\.venv\Scripts\python.exe"

cd /d "%HERE%"

if exist "%VENV_PYW%" (
    start "" "%VENV_PYW%" "%HERE%gaia_opal.py"
    exit /b 0
)
if exist "%VENV_PY%" (
    start "" "%VENV_PY%" "%HERE%gaia_opal.py"
    exit /b 0
)

REM Fallback: python systeme
where pythonw >nul 2>&1
if %errorlevel%==0 (
    start "" pythonw "%HERE%gaia_opal.py"
    exit /b 0
)
where python >nul 2>&1
if %errorlevel%==0 (
    start "" python "%HERE%gaia_opal.py"
    exit /b 0
)

echo Gaia-Opal: Python introuvable. Installe D:\Gaia\.venv ou ajoute python au PATH.
pause
exit /b 1
