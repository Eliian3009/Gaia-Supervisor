@echo off
chcp 65001 >nul
REM Ancien lanceur web :8001 — redirige vers Gaia-Opal native
echo [Gaia] :8001 desactive — redirection vers Gaia-Opal native.
call "%~dp0Lancer-GaiaOpal-Avec-Ollama.bat"
if errorlevel 1 call "%~dp0Lancer-GaiaOpal.bat"
