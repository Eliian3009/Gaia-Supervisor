@echo off
chcp 65001 >nul
REM PC local: Ollama :11434 puis Gaia-Opal (évite lag ~1s SIM)
set "HERE=%~dp0"
cd /d "%HERE%"

set "GAIA_OLLAMA_BASE=http://127.0.0.1:11434"

powershell -NoProfile -ExecutionPolicy Bypass -File "%HERE%Ensure-Ollama.ps1" -Warm -PullIfMissing
if errorlevel 1 (
  echo.
  echo [Gaia] Ollama local non pret — Opal demarre quand meme (fallback SIM ~1s).
  echo        Installe/ouvre Ollama Desktop sur CE PC, puis relance.
  timeout /t 3 >nul
)

call "%HERE%Lancer-GaiaOpal.bat"
