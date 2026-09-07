@echo off
REM Démarrage rapide d'Ollama pour Gaia-Opal
REM Ollama n'est pas installé en tant que service, on le lance manuellement

echo [GAIA-OPAL] Demarrage d'Ollama...

REM Vérifier si Ollama est dans le PATH
where ollama >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Ollama non trouve dans le PATH.
    echo [ACTION] Installer Ollama: https://ollama.ai
    pause
    exit /b 1
)

start "Ollama Server" /min ollama serve
timeout /t 3 /nobreak >nul
echo [GAIA-OPAL] Ollama demarre.
echo [GAIA-OPAL] Vous pouvez maintenant lancer Gaia-Opal.
pause