@echo off
chcp 65001 >nul
REM One-clic : crée Gaia-OS sur le Bureau (raccourci + .cmd)
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Install-DesktopShortcut.ps1"
if errorlevel 1 (
  echo Echec creation raccourci.
  pause
  exit /b 1
)
echo.
echo OK — regarde ton Bureau : Gaia-OS.lnk
pause
exit /b 0
