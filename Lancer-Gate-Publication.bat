@echo off
chcp 65001 >nul
REM Gate publication v1.0_Final
call "%~dp0scripts\launchers\dev\gate-publication.bat" %*
exit /b %ERRORLEVEL%
