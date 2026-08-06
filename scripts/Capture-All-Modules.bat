@echo off
chcp 65001 >nul
cd /d "%~dp0.."
set GAIA_BASE=%CD%
set GAIA_SIM=1
set QT_QPA_PLATFORM=offscreen
python scripts\capture_all_modules_screenshots.py
echo.
echo Galerie : docs\validation\screenshots\index.html
pause
