@echo off
chcp 65001 >nul
REM Gaia-Opal — mode EXPERT (32 modules + 5 skins)
set "HERE=%~dp0"
set "GAIA_FORCE_UI_MODE=expert"
call "%HERE%scripts\launchers\_boot.bat" %*
exit /b %ERRORLEVEL%
