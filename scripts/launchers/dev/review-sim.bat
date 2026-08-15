@echo off
chcp 65001 >nul
set "HERE=%~dp0..\.."
call "%HERE%\scripts\launchers\_common.bat" || (pause & exit /b 1)
set "GAIA_AUTOPILOT=1"
set "QT_QPA_PLATFORM=offscreen"
cd /d "%HERE%"
echo ═══ Gaia-Opal — review_loop --extended ═══
"%PY%" scripts\review_loop.py --extended
set "RC=%ERRORLEVEL%"
pause
exit /b %RC%
