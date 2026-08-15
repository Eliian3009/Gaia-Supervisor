@echo off
chcp 65001 >nul
REM Gaia-Opal — mode NOVICE
set "HERE=%~dp0"
set "GAIA_FORCE_UI_MODE=novice"
call "%HERE%scripts\launchers\_boot.bat" %*
exit /b %ERRORLEVEL%
