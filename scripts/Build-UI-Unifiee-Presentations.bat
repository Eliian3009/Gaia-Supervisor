@echo off
chcp 65001 >nul
cd /d "%~dp0.."
python scripts\build_ui_unifiee_presentations.py
if errorlevel 1 exit /b 1
python scripts\export_ui_unifiee_pdf.py
if errorlevel 1 (
  echo.
  echo HTML generes dans docs\presentation\alternatives-unifiees\
  echo PDF necessite Chrome/Chromium — ouvrir les HTML dans le navigateur puis Imprimer ^> PDF
  exit /b 0
)
echo.
echo HTML : docs\presentation\alternatives-unifiees\
echo PDF  : docs\presentation\exports\Gaia-Opal-UI-Concept-*.pdf
pause
