@echo off
chcp 65001 >nul
cd /d "%~dp0.."
python scripts\build_audience_presentation.py
if errorlevel 1 exit /b 1
python scripts\export_presentation.py
echo.
echo PDF Famille : docs\presentation\exports\Gaia-Opal-Presentation-Famille.pdf
echo PDF Entreprise : docs\presentation\exports\Gaia-Opal-Presentation-Entreprise.pdf
pause
