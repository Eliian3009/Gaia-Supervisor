@echo off
cd /d "%~dp0.."
python scripts\build_tuto_modes_html.py
if errorlevel 1 exit /b 1
echo.
echo Ouvrir: docs\presentation\tuto-modes.html
exit /b 0
