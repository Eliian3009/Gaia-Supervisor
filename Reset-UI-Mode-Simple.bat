@echo off
chcp 65001 >nul
REM Réinitialise ui_mode → novice dans config\gaia.json
set "HERE=%~dp0"
set "CFG=%HERE%config\gaia.json"
if not exist "%HERE%config" mkdir "%HERE%config"
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$p='%CFG%'; $d=@{}; if (Test-Path $p) { $d = Get-Content $p -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 5 | ConvertFrom-Json }; $d.ui_mode='novice'; $d | ConvertTo-Json | Set-Content $p -Encoding UTF8"
echo OK — ui_mode=novice dans config\gaia.json
echo Relancez Lancer-GaiaOpal-Mode-Simple.bat
pause
