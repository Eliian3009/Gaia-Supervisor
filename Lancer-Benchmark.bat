@echo off
chcp 65001 >nul
REM Menu benchmark — modèles Ollama ou boucle dev
set "HERE=%~dp0"
echo.
echo  Gaia-Opal — Benchmark
echo  [1] Modèles Ollama (qualite + debit) — recommande
echo  [2] Boucle dev (review + bench_features) — developpeurs
echo  [3] Gate publication (pytest gate)
echo.
choice /c 123 /n /m "Choix : "
if errorlevel 3 call "%HERE%scripts\launchers\dev\gate-publication.bat" & exit /b %ERRORLEVEL%
if errorlevel 2 call "%HERE%scripts\launchers\dev\benchmark-loop.bat" & exit /b %ERRORLEVEL%
call "%HERE%scripts\launchers\dev\benchmark-modeles.bat" %*
exit /b %ERRORLEVEL%
