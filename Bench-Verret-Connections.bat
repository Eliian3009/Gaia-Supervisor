@echo off
chcp 65001 >nul
REM Benchmark connexions Verret (Wi-Fi + Bluetooth) pour ecran 65"
set "HERE=%~dp0"
cd /d "%HERE%.."

set "GAIA_BASE=%CD%"
set "GAIA_NET_BACKEND=windows"
set "GAIA_BT_BACKEND=windows"
if "%GAIA_VERRET_WIFI%"=="" set "GAIA_VERRET_WIFI=Verret"
if "%GAIA_VERRET_BT%"=="" set "GAIA_VERRET_BT=Verret-TV-65"
if "%GAIA_VERRET_SCREEN%"=="" set "GAIA_VERRET_SCREEN=65-pouces"

echo [Gaia] Bench Verret Wi-Fi=%GAIA_VERRET_WIFI% BT=%GAIA_VERRET_BT% ecran=%GAIA_VERRET_SCREEN%
echo [Gaia] Si WPA: set GAIA_VERRET_WIFI_PASS=ton_mot_de_passe avant de lancer.

set "PY=D:\Gaia\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"

"%PY%" "%CD%\scripts\bench_gaia_full.py" --json "%CD%\bench_verret.json"
echo.
echo Rapport: BENCH-RAPPORT-CUDA-VERRET.md  JSON: bench_verret.json
pause
