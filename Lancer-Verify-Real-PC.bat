@echo off
call "%~dp0scripts\launchers\dev\verify-real-pc.bat" %*
exit /b %ERRORLEVEL%
