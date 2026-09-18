@echo off
setlocal
cd /d "%~dp0"
title Ga-iA Opal
echo ========================================
echo   Ga-iA Opal — Accueil Gravure
echo ========================================
where python >nul 2>&1
if errorlevel 1 (
  echo [ERREUR] Python introuvable dans le PATH.
  echo Installe Python 3.11+ ou lance depuis le venv.
  pause
  exit /b 1
)
echo Pre-vol Ollama...
python -c "from modules.preflight import run_preflight; r=run_preflight(); print(r.summary_fr()); raise SystemExit(0 if r.ok else 0)"
if errorlevel 1 (
  echo [WARN] Pre-vol a signale un probleme — Opal demarre quand meme.
)
echo Lancement Opal...
python gaia_opal.py
if errorlevel 1 (
  echo [ERREUR] Opal a quitte avec un code %ERRORLEVEL%.
  pause
  exit /b %ERRORLEVEL%
)
endlocal
