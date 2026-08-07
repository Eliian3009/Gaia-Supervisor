@echo off
chcp 65001 >nul
REM =====================================================================
REM Gaia-Opal DIAGNOSTIC — capture tous les flux dans un log parallele
REM (ne pas utiliser start "" : on garde la fenetre ouverte pour lire)
REM =====================================================================
set "HERE=%~dp0"
cd /d "%HERE%"

set "VENV_PY=D:\Gaia\.venv\Scripts\python.exe"
set "LOG=%HERE%logs\gaia-diag-%date:~6,4%%date:~3,2%%date:~0,2%-%time:~0,2%%time:~3,2%%time:~6,2%.log"
if not exist "%HERE%logs" mkdir "%HERE%logs"

echo [DIAG] %date% %time% > "%LOG%"
echo [DIAG] HERE=%HERE% >> "%LOG%"
echo [DIAG] VENV_PY=%VENV_PY% >> "%LOG%"

if exist "%VENV_PY%" (
    echo [DIAG] venv trouve, lancement direct >> "%LOG%"
    "%VENV_PY%" "%HERE%gaia_opal_run.py" >> "%LOG%" 2>&1
    set "RC=%errorlevel%"
) else (
    echo [DIAG] venv INTROUVABLE %VENV_PY% >> "%LOG%"
    python "%HERE%gaia_opal_run.py" >> "%LOG%" 2>&1
    set "RC=%errorlevel%"
)

echo [DIAG] FIN rc=%RC% >> "%LOG%"
echo.
echo [DIAG] Log ecrit dans : %LOG%
echo [DIAG] rc=%RC% — appuie sur une touche pour fermer
pause >nul
