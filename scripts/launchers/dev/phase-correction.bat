@echo off
chcp 65001 >nul
set "HERE=%~dp0..\.."
call "%HERE%\scripts\launchers\_common.bat" || (pause & exit /b 1)
set "GAIA_SIM=1"
set "QT_QPA_PLATFORM=offscreen"
set "GAIA_AUTOPILOT=1"
cd /d "%HERE%"
"%PY%" scripts\phase_correction_runner.py --all --screenshots %*
if errorlevel 1 (
  echo Certaines etapes ont echoue — voir PHASE-CORRECTION-latest.md
) else (
  echo Toutes les phases OK — voir docs\validation\screenshots\index.html
)
pause
exit /b %ERRORLEVEL%
