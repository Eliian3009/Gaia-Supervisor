@echo off
chcp 65001 >nul
REM Force le mode expert (sidebar 5 groupes, 21 modules)
set "HERE=%~dp0"
set "GAIA_FORCE_UI_MODE=expert"
call "%HERE%Lancer-GaiaOpal.bat"
