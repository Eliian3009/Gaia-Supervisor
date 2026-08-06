@echo off
chcp 65001 >nul
cd /d "%~dp0.."
python scripts\build_ergonomie_presentation.py
if errorlevel 1 exit /b 1
python scripts\export_ergonomie_pdf.py
if errorlevel 1 exit /b 1
echo.
echo HTML : docs\presentation\presentation-ergonomie.html
echo PDF  : docs\presentation\exports\Gaia-Opal-Presentation-Ergonomie.pdf
pause
