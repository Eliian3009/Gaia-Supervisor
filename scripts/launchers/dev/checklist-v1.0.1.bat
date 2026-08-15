@echo off
chcp 65001 >nul
REM OBSOLETE v1.0.1 — voir gate-publication.bat
set "HERE=%~dp0..\.."
call "%HERE%\scripts\launchers\_common.bat" || (pause & exit /b 1)
set "GAIA_AUTOPILOT=1"
set "QT_QPA_PLATFORM=offscreen"
cd /d "%HERE%"
set "FAIL=0"
"%PY%" scripts\benchmark_loop.py || set "FAIL=1"
"%PY%" -m pytest tests\test_apps_smoke.py -q --tb=line || set "FAIL=1"
"%PY%" scripts\review_loop.py || set "FAIL=1"
pause
exit /b %FAIL%
