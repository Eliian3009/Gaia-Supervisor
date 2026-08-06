@echo off
chcp 65001 >nul
REM Raccourci racine → installer\Install-Gaia.bat
call "%~dp0installer\Install-Gaia.bat" %*
