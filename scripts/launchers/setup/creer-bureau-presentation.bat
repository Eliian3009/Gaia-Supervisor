@echo off
chcp 65001 >nul
set "HERE=%~dp0..\..\.."
cd /d "%HERE%"
powershell -NoProfile -ExecutionPolicy Bypass -File "%HERE%Install-DesktopPresentation.ps1"
if errorlevel 1 (echo Echec. & pause & exit /b 1)
echo OK — raccourcis presentation sur le Bureau
pause
exit /b 0
