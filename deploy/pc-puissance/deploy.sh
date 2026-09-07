#!/bin/bash
# 🚀 Script de déploiement PC-Puissance (Windows 11)
# Usage: ./deploy.sh

set -e

echo "============================================"
echo "  Gaia-Opal — Déploiement PC-Puissance"
echo "============================================"
echo

# Vérifier qu'on est sur Windows
if [[ "$OSTYPE" != "msys" && "$OSTYPE" != "win32" ]]; then
    echo "❌ Ce script doit être exécuté sur Windows 11 (Git Bash)"
    exit 1
fi

# 1. Cloner le projet
echo "[1/6] Clonage du projet..."
if [ ! -d "Gaia-Supervisor" ]; then
    git clone https://github.com/Eliian3009/Gaia-Supervisor.git
fi
cd Gaia-Supervisor

# 2. Créer le venv
echo "[2/6] Création du venv..."
py -3.11 -m venv .venv

# 3. Installer les dépendances
echo "[3/6] Installation des dépendances..."
.venv/Scripts/pip install -r requirements.txt
.venv/Scripts/pip install PyQt6 requests faster-whisper pyttsx3

# 4. Installer Ollama
echo "[4/6] Installation d'Ollama..."
if ! command -v ollama &> /dev/null; then
    winget install Ollama.Ollama
fi

# 5. Télécharger les modèles
echo "[5/6] Téléchargement des modèles..."
ollama pull hf.co/JonathanColetti/Qwen3.8-27B-Uncensored-GGUF:Q4_K_M
ollama pull hf.co/unsloth/Qwen2.5-VL-7B-Instruct-GGUF:Q4_K_M
ollama pull nomic-embed-text:latest

# 6. Configurer l'IP fixe
echo "[6/6] Configuration IP fixe..."
# Configuration via PowerShell (admin)
powershell -Command "
\$adapter = Get-NetAdapter | Where-Object {\$_.Status -eq 'Up'} | Select-Object -First 1
New-NetIPAddress -InterfaceIndex \$adapter.ifIndex -IPAddress 10.0.0.1 -PrefixLength 24 -DefaultGateway 10.0.0.1
Set-DnsClientServerAddress -InterfaceIndex \$adapter.ifIndex -ServerAddresses 10.0.0.1, 8.8.8.8
"

echo
echo "============================================"
echo "  ✅ PC-Puissance déployé avec succès !"
echo "============================================"
echo
echo "Prochaines étapes :"
echo "  1. Vérifier l'IP : ipconfig"
echo "  2. Lancer Gaia-Opal : . .venv/Scripts/activate && python gaia_opal_run.py"
echo "  3. Vérifier : curl http://10.0.0.1:8080"
echo
echo "Pour le mini-PC, voir deploy/mini-pc/"