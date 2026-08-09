@echo off
chcp 65001 >nul
REM =====================================================================
REM Gaia-Opal — Reset du mode UI vers SIMPLE (novice)
REM Ecrit ui_mode=novice dans <base>\config\gaia.json, le fichier lu par
REM core/gaia_common.py (CONFIG_PATH = GAIA_BASE/config/gaia.json).
REM Base resolue comme gaia_opal_run.py : env GAIA_BASE > gaia.json "base" > HERE.
REM N'appelle PAS gaia_opal_run.py : c'est un reset, pas un lancement.
REM =====================================================================
set "HERE=%~dp0"
if not exist "%HERE%config" mkdir "%HERE%config"

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$here='%HERE%'; $base=$env:GAIA_BASE; if (-not $base) { try { $base=(Get-Content -Raw ($here+'gaia.json') -ErrorAction Stop | ConvertFrom-Json).base } catch {} }; if (-not $base) { $base=$here }; $dir=Join-Path $base 'config'; if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }; $p=Join-Path $dir 'gaia.json'; $d=@{}; if (Test-Path $p) { $d = Get-Content $p -Raw -ErrorAction Stop | ConvertFrom-Json }; $d.ui_mode='novice'; $d | ConvertTo-Json | Set-Content $p -Encoding UTF8; Write-Host ('OK — ui_mode=novice dans ' + $p)"

echo Relancez Lancer-GaiaOpal-Mode-Simple.bat
pause
