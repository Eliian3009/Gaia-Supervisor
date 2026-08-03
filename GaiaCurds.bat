@echo off
chcp 65001 >nul
REM GaiaCurds — anciennement :8001 / supervisor.py
REM Sur cette branche : redirection vers Gaia-Opal native (pas de serveur web).
echo [Gaia] GaiaCurds: :8001 desactive — redirection vers Gaia-Opal native.
call "%~dp0Lancer-GaiaOpal-Avec-Ollama.bat"
if errorlevel 1 call "%~dp0Lancer-GaiaOpal.bat"
