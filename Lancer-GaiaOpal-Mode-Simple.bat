@echo off
chcp 65001 >nul
REM Gaia-Opal — mode simple (interface chat comme le PDF tutoriel)
set "HERE=%~dp0"
set "GAIA_FORCE_UI_MODE=novice"
call "%HERE%Lancer-GaiaOpal.bat"
