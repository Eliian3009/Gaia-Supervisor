@echo off
setlocal EnableDelayedExpansion
chcp 65001 >nul
REM =====================================================================
REM Gaia-Opal DIAGNOSTIC — Volume V1 « Lancement »
REM   * resout GAIA_BASE sans chemin en dur (env > gaia.json > dossier repo)
REM   * cree {GAIA_BASE}\logs si absent
REM   * capture TOUS les flux dans un log parallele UTF-8
REM   * affiche la fin de gaia_crash.log si la garde anti-crash a mordu
REM   * garde la fenetre ouverte (ne JAMAIS utiliser start "" ici)
REM =====================================================================
set "HERE=%~dp0"
cd /d "%HERE%"

REM --- 1) Base + horodatage : une seule passe PowerShell (aucun chemin en dur)
set "TS="
set "IDX=0"
for /f "usebackq delims=" %%L in (`powershell -NoProfile -ExecutionPolicy Bypass -Command "$here='%HERE%'.TrimEnd('\'); $b=$env:GAIA_BASE; $j=Join-Path $here 'gaia.json'; if((-not $b) -and (Test-Path $j)){ try{ $b=(ConvertFrom-Json (Get-Content -Raw -Encoding UTF8 $j)).base }catch{} }; if(-not $b){ $b=$here }; Write-Output $b; Write-Output (Get-Date -Format 'yyyyMMdd-HHmmss')"`) do (
    set /a IDX+=1
    if "!IDX!"=="1" set "GAIA_BASE=%%L"
    if "!IDX!"=="2" set "TS=%%L"
)
if not defined GAIA_BASE set "GAIA_BASE=%HERE:~0,-1%"
if not defined TS set "TS=notimestamp"

REM --- 2) Chemins derives (venv officiel + logs) : tout depend de GAIA_BASE
set "VENV_PY=%GAIA_BASE%\.venv\Scripts\python.exe"
set "LOGDIR=%GAIA_BASE%\logs"
set "CRASHLOG=%LOGDIR%\gaia_crash.log"
if not exist "%LOGDIR%" mkdir "%LOGDIR%" 2>nul
if not exist "%LOGDIR%" set "LOGDIR=%HERE%logs"
if not exist "%LOGDIR%" mkdir "%LOGDIR%" 2>nul
set "LOG=%LOGDIR%\gaia-diag-%TS%.log"

REM --- 3) UTF-8 de bout en bout + garde anti-crash bavarde
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
set "GAIA_CRASH_LOG=%CRASHLOG%"
set "GAIA_CRASH_DIALOG=0"

>  "%LOG%" echo [DIAG] %TS%
>> "%LOG%" echo [DIAG] HERE=%HERE%
>> "%LOG%" echo [DIAG] GAIA_BASE=%GAIA_BASE%
>> "%LOG%" echo [DIAG] VENV_PY=%VENV_PY%
>> "%LOG%" echo [DIAG] CRASHLOG=%CRASHLOG%

echo [DIAG] GAIA_BASE=%GAIA_BASE%
echo [DIAG] log=%LOG%

REM --- 4) Choix de l'interpreteur : venv officiel, sinon python du PATH
set "PY="
if exist "%VENV_PY%" (
    set "PY=%VENV_PY%"
    >> "%LOG%" echo [DIAG] venv trouve
) else (
    >> "%LOG%" echo [DIAG] venv INTROUVABLE %VENV_PY% — repli sur python du PATH
    where python >nul 2>&1
    if not errorlevel 1 set "PY=python"
)
if not defined PY (
    >> "%LOG%" echo [DIAG] AUCUN python utilisable
    echo [DIAG] Aucun Python utilisable — installe %GAIA_BASE%\.venv ou ajoute python au PATH.
    pause >nul
    exit /b 1
)

REM --- 5) Empreinte de l'environnement (versions, PyQt6) avant le lancement
"%PY%" -c "import sys;print('[DIAG] python',sys.version.split()[0],sys.executable)" >> "%LOG%" 2>&1
"%PY%" -c "import PyQt6.QtCore as c;print('[DIAG] PyQt6',c.QT_VERSION_STR)" >> "%LOG%" 2>&1

REM --- 6) Lancement reel, tous flux captures (errorlevel lu HORS bloc parenthese)
>> "%LOG%" echo [DIAG] lancement gaia_opal_run.py
"%PY%" "%HERE%gaia_opal_run.py" >> "%LOG%" 2>&1
set "RC=!errorlevel!"

>> "%LOG%" echo [DIAG] FIN rc=!RC!

REM --- 7) Verdict lisible sans ouvrir le fichier
echo.
echo [DIAG] rc=!RC!
echo [DIAG] Log complet : %LOG%
if exist "%CRASHLOG%" (
    echo.
    echo [DIAG] ---- fin de %CRASHLOG% ----
    powershell -NoProfile -ExecutionPolicy Bypass -Command "Get-Content -Tail 25 -Encoding UTF8 '%CRASHLOG%'"
)
echo.
echo [DIAG] Appuie sur une touche pour fermer.
pause >nul
REM %RC% est developpe AVANT endlocal (parse de la ligne entiere) : rc preserve
endlocal & exit /b %RC%
