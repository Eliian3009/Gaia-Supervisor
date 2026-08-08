@echo off
chcp 65001 >nul
cd /d "%~dp0.."
python scripts\build_formation_complete.py
if errorlevel 1 exit /b 1
python scripts\export_formation_pdf.py
if errorlevel 1 exit /b 1
echo.
echo Formation ultra-complete generee.
echo HTML : docs\formation\parcours-developpeur-complet.html
echo PDF  : docs\formation\exports\Gaia-Formation-Developpeur-Complet.pdf
pause
