#!/bin/bash
# 🚀 Script de déploiement Mini-PC (Omarchy)
# Usage: ./deploy.sh

set -e

echo "============================================"
echo "  Gaia-Opal — Déploiement Mini-PC"
echo "============================================"
echo

# Vérifier qu'on est sur Omarchy/Arch
if ! command -v pacman &> /dev/null; then
    echo "❌ Ce script doit être exécuté sur Omarchy (Arch Linux)"
    exit 1
fi

# 1. Mise à jour système
echo "[1/7] Mise à jour système..."
sudo pacman -Syu --noconfirm

# 2. Installer les dépendances
echo "[2/7] Installation des dépendances..."
sudo pacman -S --noconfirm python python-pip python-virtualenv git docker docker-compose

# 3. Cloner le projet
echo "[3/7] Clonage du projet..."
if [ ! -d "Gaia-Supervisor" ]; then
    git clone https://github.com/Eliian3009/Gaia-Supervisor.git
fi
cd Gaia-Supervisor

# 4. Configurer l'IP fixe
echo "[4/7] Configuration IP fixe..."
sudo bash -c 'cat > /etc/systemd/network/20-wired.network << EOF
[Match]
Name=eth0

[Network]
Address=10.0.0.2/24
Gateway=10.0.0.1
DNS=10.0.0.1
DNS=8.8.8.8
EOF'
sudo systemctl restart systemd-networkd

# 5. Installer Ollama
echo "[5/7] Installation d'Ollama..."
if ! command -v ollama &> /dev/null; then
    curl -fsSL https://ollama.ai/install.sh | sh
fi

# 6. Télécharger les modèles
echo "[6/7] Téléchargement des modèles..."
ollama pull nomic-embed-text:latest
ollama pull qwen3:8b

# 7. Démarrer Docker
echo "[7/7] Démarrage de Docker..."
sudo systemctl enable docker
sudo systemctl start docker
sudo usermod -aG docker $USER

echo
echo "============================================"
echo "  ✅ Mini-PC déployé avec succès !"
echo "============================================"
echo
echo "Prochaines étapes :"
echo "  1. Déployer Qdrant : cd deploy/mini-pc && docker compose up -d"
echo "  2. Lancer le RAG Server : python rag_server.py"
echo "  3. Vérifier : curl http://10.0.0.2:6333/collections"
echo
echo "Pour le PC-Puissance, voir deploy/pc-puissance/"