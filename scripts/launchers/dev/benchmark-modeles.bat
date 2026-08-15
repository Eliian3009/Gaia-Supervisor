@echo off
chcp 65001 >nul
REM Benchmark modèles Ollama (qualité + débit)
set "HERE=%~dp0..\.."
call "%HERE%\scripts\launchers\_common.bat" || (pause & exit /b 1)
cd /d "%HERE%"
echo ═══ Gaia-Opal — benchmark modèles ═══
"%PY%" scripts\run_model_benchmark.py %*
set "RC=%ERRORLEVEL%"
echo Rapport : BENCHMARK-MODELES.md
pause
exit /b %RC%
