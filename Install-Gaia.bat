@echo off
REM Wrapper racine — l'installateur réel est installer\Install-Gaia.bat
call "%~dp0installer\Install-Gaia.bat" %*
exit /b %ERRORLEVEL%
