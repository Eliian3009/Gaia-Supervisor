@echo off
chcp 65001 >nul
REM Assure Ollama UP puis lance Gaia-Opal (évite le lag ~1s fallback SIM)
set "HERE=%~dp0"
cd /d "%HERE%"

powershell -NoProfile -ExecutionPolicy Bypass -File "%HERE%Ensure-Ollama.ps1" -Warm -PullIfMissing
if errorlevel 1 (
  echo.
  echo [Gaia] Ollama non pret — Opal demarrera quand meme (fallback SIM lent ~1s).
  echo        Corrige Ollama puis relance ce script.
  timeout /t 3 >nul
)

call "%HERE%Lancer-GaiaOpal.bat"
