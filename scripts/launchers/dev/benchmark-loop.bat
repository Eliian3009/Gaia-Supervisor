@echo off
chcp 65001 >nul
set "HERE=%~dp0..\.."
call "%HERE%\scripts\launchers\_common.bat" || (pause & exit /b 1)
set "GAIA_AUTOPILOT=1"
set "QT_QPA_PLATFORM=offscreen"
cd /d "%HERE%"
echo ═══ Gaia-Opal — benchmark_loop ═══
"%PY%" scripts\benchmark_loop.py
set "RC=%ERRORLEVEL%"
echo Rapport : docs\archive\BENCHMARK-BOUCLE-latest.md
pause
exit /b %RC%
