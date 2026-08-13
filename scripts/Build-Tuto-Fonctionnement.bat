@echo off
chcp 65001 >nul
cd /d "%~dp0.."
python scripts\capture_tuto_screenshots.py
if errorlevel 1 echo WARN: captures tuto partielles
python scripts\capture_all_modules_screenshots.py
if errorlevel 1 echo WARN: captures modules partielles
python scripts\build_tuto_fonctionnement.py
if errorlevel 1 exit /b 1
python scripts\export_tuto_fonctionnement_pdf.py
echo.
echo Markdown : docs\tuto\TUTO-FONCTIONNEMENT.md
echo HTML     : docs\tuto\tuto-fonctionnement.html
echo PDF      : docs\presentation\exports\Gaia-Opal-Tuto-Fonctionnement.pdf
pause
