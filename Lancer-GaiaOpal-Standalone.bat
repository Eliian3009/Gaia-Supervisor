@echo off
REM Gaia-Opal v2.0 — Launcher Standalone PC-Only
REM Mode standalone : PC-Puissance uniquement (pas de mini-pc)
REM RTX 4070Ti, 32 Go RAM, Qwen3.8-27B-Uncensored-GGUF:Q4_K_M

echo ============================================
echo  Gaia-Opal v2.0 — Mode Standalone PC-Only
echo ============================================
echo.

set GAIA_STANDALONE=1
set GAIA_MESH_DISABLED=1
set GAIA_OLLAMA_HOST=127.0.0.1
set GAIA_TEST_MODE=0

echo [INFO] Mode standalone active
echo [INFO] Ollama: localhost:127.0.0.1
echo [INFO] Mesh: desactive
echo.

cd /d "%~dp0"

REM Vérifier le venv
IF NOT EXIST ".venv\Scripts\python.exe" (
    echo [ERREUR] Venv introuvable.
    echo [ACTION] Lancer: python -m venv .venv
    pause
    exit /b 1
)

REM Vérifier Ollama
ollama --version >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Ollama non installe ou non dans le PATH
    echo [ACTION] Installer Ollama: https://ollama.ai
    pause
    exit /b 1
)

REM Vérifier le modèle optimisé
ollama list | findstr /i "qwen3.8-27b-gaia" >nul 2>&1
if errorlevel 1 (
    echo [ATTENTION] Modele qwen3.8-27b-gaia non trouve
    echo [ACTION] Lancer: ollama create qwen3.8-27b-gaia -f config/Qwen3.8-27B-Gaia-Optimized
    pause
    exit /b 1
)

REM Lancer Gaia-Opal
echo [INFO] Lancement de Gaia-Opal...
echo.

.venv\Scripts\python.exe gaia_opal_run.py

echo.
echo [INFO] Gaia-Opal termine
pause