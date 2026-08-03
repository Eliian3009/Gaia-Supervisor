@echo off
chcp 65001 >nul
REM Lance Gaia-Supervisor (backend FastAPI :8001) + ouvre l'UI web (hub Cursor).
REM Tout en local, via le venv D:\Gaia\.venv (cv2 resolu depuis D:\Gaia\site_ext).
set "HERE=%~dp0"
set "VENV=D:\Gaia\.venv\Scripts\python.exe"
set "BOOT_LOG=D:\Gaia\logs\supervisor_boot.log"

cd /d "%HERE%"

REM Deja en cours ?
netstat -ano 2>nul | findstr ":8001" | findstr "LISTENING" >nul
if %errorlevel%==0 (
    start "" "http://127.0.0.1:8001"
    exit /b 0
)

REM Lance le serveur en arriere-plan
if exist "%VENV%" (
    start "" /min "%VENV%" "%HERE%supervisor.py" > "%BOOT_LOG%" 2>&1
) else (
    where python >nul 2>&1 && start "" /min python "%HERE%supervisor.py" > "%BOOT_LOG%" 2>&1
)

REM Attendre le port puis ouvrir l'UI
set "i=0"
:wait
netstat -ano 2>nul | findstr ":8001" | findstr "LISTENING" >nul
if %errorlevel%==0 goto open
set /a i+=1
if %i% geq 30 (
    echo Gaia-Supervisor: le serveur n'a pas demarre. Voir %BOOT_LOG%
    pause
    exit /b 1
)
timeout /t 1 >nul
goto wait

:open
start "" "http://127.0.0.1:8001"
exit /b 0
