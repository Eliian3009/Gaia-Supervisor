@echo off
chcp 65001 >nul
REM Gaia-Opal — lanceur principal (boot unique via gaia_opal_run.py)
set "HERE=%~dp0"
call "%HERE%scripts\launchers\_boot.bat" %*
exit /b %ERRORLEVEL%
