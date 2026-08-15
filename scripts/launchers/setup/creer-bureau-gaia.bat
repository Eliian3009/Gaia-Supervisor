@echo off
chcp 65001 >nul
set "HERE=%~dp0..\..\.."
cd /d "%HERE%"
powershell -NoProfile -ExecutionPolicy Bypass -File "%HERE%Install-DesktopShortcut.ps1"
if errorlevel 1 (echo Echec creation raccourci. & pause & exit /b 1)
echo OK — regarde ton Bureau : Gaia-OS.lnk
pause
exit /b 0
