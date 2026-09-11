@echo off
REM Lanceur principal Windows : gaia_opal_run.py → os.py native → gaia_opal.py
set "HERE=%~dp0"
if "%HERE:~-1%"=="\" set "HERE=%HERE:~0,-1%"
call "%HERE%\scripts\launchers\_boot.bat" %*
exit /b %ERRORLEVEL%
