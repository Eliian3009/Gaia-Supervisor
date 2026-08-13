@echo off
chcp 65001 >nul
cd /d "%~dp0"
set GAIA_BASE=%CD%
set GAIA_SIM=1
set QT_QPA_PLATFORM=offscreen
set GAIA_AUTOPILOT=1
python scripts\phase_correction_runner.py --all --screenshots
if errorlevel 1 (
  echo.
  echo Certaines etapes ont echoue — voir PHASE-CORRECTION-latest.md
) else (
  echo.
  echo Toutes les phases OK — voir docs\validation\screenshots\index.html
)
pause
