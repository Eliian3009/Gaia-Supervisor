@echo off
chcp 65001 >nul
REM =====================================================================
REM Gaia-Opal — Lanceur MODE EXPERT (sidebar 5 groupes, tous les outils,
REM logs, config, console)
REM Mode force via GAIA_FORCE_UI_MODE=expert, lu par core/ui_mode.py
REM (prioritaire sur la valeur persistee ui_mode de <base>\config\gaia.json).
REM Redirection logs/ geree par gaia_opal_run.py (GAIA_ACTION_LOG=1).
REM Norme: aucun chemin en dur -> HERE = dossier du .bat (racine repo).
REM =====================================================================
set "HERE=%~dp0"
call "%HERE%scripts\gaia_real_env.bat"
REM GAIA_BASE est RESOLU par gaia_opal_run.py depuis gaia.json ("base": ...).
REM NE PAS forcer GAIA_BASE ici : sinon le re-exec vers le venv PyQt6 saute
REM (venv = <base>\.venv) et l'UI ne s'affiche pas (python systeme sans PyQt6).

REM --- Mode expert : env lu par core/ui_mode.get_ui_mode() ---
set "GAIA_FORCE_UI_MODE=expert"

cd /d "%HERE%"

REM --- Ollama check (optionnel) ---
if "%GAIA_SKIP_OLLAMA%"=="1" goto :skip_ollama
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "try { $r=Invoke-WebRequest -Uri 'http://127.0.0.1:11434/api/tags' -UseBasicParsing -TimeoutSec 2; exit 0 } catch { exit 1 }" >nul 2>&1
if errorlevel 1 (
  echo [Gaia] Ollama local down — lance Lancer-GaiaOpal-Avec-Ollama.bat
)
:skip_ollama

REM --- Python: venv local du repo en priorite (pas de chemin en dur) ---
set "LOCAL_PY=%HERE%.venv\Scripts\python.exe"

if exist "%LOCAL_PY%" (
    start "" "%LOCAL_PY%" "%HERE%gaia_opal_run.py"
    goto :done
)
where python >nul 2>&1
if %errorlevel%==0 (
    start "" python "%HERE%gaia_opal_run.py"
    goto :done
)

echo Gaia-Opal: Python introuvable. Cree un .venv ou ajoute python au PATH.
pause
exit /b 1

:done
echo Gaia-Opal demarre en MODE EXPERT (log dans logs/gaia-opal-*.log)
exit /b 0
