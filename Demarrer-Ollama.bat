@echo off
REM Démarrage rapide d'Ollama pour Gaia-Opal
REM Ollama n'est pas installé en tant que service, on le lance manuellement

echo [GAIA-OPAL] Demarrage d'Ollama...
start "Ollama Server" /min "C:\Users\sangoku\AppData\Local\Programs\Ollama\ollama.exe" serve
timeout /t 3 /nobreak >nul
echo [GAIA-OPAL] Ollama demarré.
echo [GAIA-OPAL] Vous pouvez maintenant lancer Gaia-Opal.
pause