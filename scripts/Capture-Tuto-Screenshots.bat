@echo off
cd /d "%~dp0.."
set GAIA_BASE=%CD%
set GAIA_SIM=1
set QT_QPA_PLATFORM=offscreen
python scripts\capture_tuto_screenshots.py
if errorlevel 1 exit /b 1
echo.
echo Screenshots : docs\tuto\screenshots\
exit /b 0
