@echo off
chcp 65001 >nul
REM GaiaCurds — Lanceur propre pour Gaia-Supervisor.
REM 1. Lance supervisor.py dans le venv D:\Gaia\.venv (sortie masquée)
REM 2. Attend le port 8001
REM 3. Ouvre l'UI dans le navigateur par défaut
set "HERE=%~dp0"
set "VENV=D:\Gaia\.venv\Scripts\pythonw.exe"
set "BOOT=D:\Gaia\logs\gaiacurds_boot.log"

cd /d "%HERE%"

REM Deja en cours ?
netstat -ano 2>nul | findstr ":8001" | findstr "LISTENING" >nul
if %errorlevel%==0 (
    start "" "http://127.0.0.1:8001"
    exit /b 0
)

REM Lance le serveur en arriere-plan
if exist "%VENV%" (
    start "" /min "%VENV%" "%HERE%supervisor.py" > "%BOOT%" 2>&1
) else (
    where python >nul 2>&1 && start "" /min python "%HERE%supervisor.py" > "%BOOT%" 2>&1
)

REM Attend le port
set "i=0"
:wait
netstat -ano 2>nul | findstr ":8001" | findstr "LISTENING" >nul
if %errorlevel%==0 goto open
set /a i+=1
if %i% geq 40 (
    echo GaiaCurds: serveur non demarre. Voir %BOOT%
    pause
    exit /b 1
)
timeout /t 1 >nul
goto wait

:open
start "" "http://127.0.0.1:8001"
exit /b 0
