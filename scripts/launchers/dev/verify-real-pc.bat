@echo off
chcp 65001 >nul
set "HERE=%~dp0..\.."
call "%HERE%\scripts\launchers\_common.bat" || (pause & exit /b 1)
cd /d "%HERE%"
echo ═══ Gaia-Opal — verify_real_pc ═══
"%PY%" scripts\verify_real_pc.py
set "RC=%ERRORLEVEL%"
pause
exit /b %RC%
