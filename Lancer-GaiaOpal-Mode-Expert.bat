@echo off
REM Mode expert
set "GAIA_FORCE_UI_MODE=expert"
set "HERE=%~dp0"
if "%HERE:~-1%"=="\" set "HERE=%HERE:~0,-1%"
call "%HERE%\scripts\launchers\_boot.bat" %*
exit /b %ERRORLEVEL%
