#!/bin/bash
# ═══════════════════════════════════════════════════════════════════════════════
# Gaia-Opal — Script de configuration automatique pour le Mini-PC (Omarchy)
# ═══════════════════════════════════════════════════════════════════════════════
#
# Ce script configure automatiquement le mini-PC à partir des informations
# stockées dans le dépôt GitHub Gaia-Supervisor.
#
# Usage :
#   curl -sSL https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/main/deploy/mini-pc/setup.sh | bash
#   ou
#   wget -qO- https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/main/deploy/mini-pc/setup.sh | bash
#
# Prérequis :
#   - Omarchy (Arch Linux) installé
#   - Connexion internet
#   - Accès sudo
#
# ═══════════════════════════════════════════════════════════════════════════════

set -e

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

REPO_URL="https://github.com/Eliian3009/Gaia-Supervisor.git"
INSTALL_DIR="/opt/gaia-supervisor"
MINI_PC_IP="10.0.0.2"
QDRANT_PORT=6333
RAG_PORT=8000
RUST_PORT=8080
OLLAMA_PORT=11434

# Couleurs
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[OK]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# ═══════════════════════════════════════════════════════════════════════════════
# VÉRIFICATIONS PRÉLIMINAIRES
# ═══════════════════════════════════════════════════════════════════════════════

echo ""
echo "═══════════════════════════════════════════════════════════════════════════════"
echo "  🦀 Gaia-Opal — Configuration automatique Mini-PC"
echo "═══════════════════════════════════════════════════════════════════════════════"
echo ""

# Vérifier qu'on est sur Arch/Omarchy
if [ ! -f /etc/arch-release ]; then
    log_warn "Ce script est conçu pour Omarchy (Arch Linux)"
    log_warn "Détecté: $(uname -a)"
    read -p "Continuer quand même ? (o/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Oo]$ ]]; then
        exit 1
    fi
fi

# Vérifier sudo
if [ "$EUID" -eq 0 ]; then
    log_warn "Ne pas exécuter en root. Utilisez un utilisateur normal avec sudo."
    exit 1
fi

if ! sudo -n true 2>/dev/null; then
    log_error "Accès sudo requis. Mot de passe demandé :"
    sudo -v
fi

# Vérifier la connexion internet
if ! ping -c 1 -W 3 github.com &>/dev/null; then
    log_error "Pas de connexion internet (github.com inaccessible)"
    exit 1
fi
log_success "Connexion internet OK"

# ═══════════════════════════════════════════════════════════════════════════════
# INSTALLATION DES DÉPENDANCES SYSTÈME
# ═══════════════════════════════════════════════════════════════════════════════

log_info "Installation des dépendances système..."

sudo pacman -Syu --noconfirm \
    git \
    python \
    python-pip \
    docker \
    docker-compose \
    curl \
    wget \
    base-devel \
    openssl \
    pkg-config \
    2>/dev/null || true

# Activer Docker
sudo systemctl enable --now docker 2>/dev/null || true
sudo usermod -aG docker "$USER" 2>/dev/null || true

log_success "Dépendances système installées"

# ═══════════════════════════════════════════════════════════════════════════════
# CLONAGE DU DÉPÔT
# ═══════════════════════════════════════════════════════════════════════════════

log_info "Clonage du dépôt GitHub..."

if [ -d "$INSTALL_DIR" ]; then
    log_warn "Le dossier $INSTALL_DIR existe déjà"
    cd "$INSTALL_DIR"
    git pull origin main
else
    sudo mkdir -p "$INSTALL_DIR"
    sudo chown "$USER:$USER" "$INSTALL_DIR"
    git clone "$REPO_URL" "$INSTALL_DIR"
    cd "$INSTALL_DIR"
fi

log_success "Dépôt cloné dans $INSTALL_DIR"

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION RUST CORE
# ═══════════════════════════════════════════════════════════════════════════════

log_info "Compilation du Rust Core..."

# Installer Rust si absent
if ! command -v cargo &>/dev/null; then
    log_info "Installation de Rust..."
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
    source "$HOME/.cargo/env"
fi

# Compiler le Rust Core
cd "$INSTALL_DIR/rust_core"
cargo build --release --target x86_64-unknown-linux-gnu

log_success "Rust Core compilé"

# Installer le binaire
sudo mkdir -p /opt/gaia-rust-core
sudo cp target/x86_64-unknown-linux-gnu/release/gaia-rust-core /opt/gaia-rust-core/
sudo chmod +x /opt/gaia-rust-core/gaia-rust-core

# Installer le service systemd
sudo cp "$INSTALL_DIR/deploy/mini-pc/gaia-rust.service" /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable gaia-rust.service

log_success "Rust Core installé (service systemd)"

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION QDRANT + RAG SERVER (Docker)
# ═══════════════════════════════════════════════════════════════════════════════

log_info "Configuration de Qdrant et RAG Server..."

cd "$INSTALL_DIR/deploy/mini-pc"

# Créer le Dockerfile pour le RAG Server
cat > Dockerfile << 'DOCKERFILE'
FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir \
    fastapi \
    uvicorn \
    httpx \
    pydantic

COPY rag_server.py .

EXPOSE 8000

CMD ["uvicorn", "rag_server:app", "--host", "0.0.0.0", "--port", "8000"]
DOCKERFILE

# Démarrer les containers
docker compose up -d --build

log_success "Qdrant et RAG Server démarrés"

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION OLLAMA (si présent)
# ═══════════════════════════════════════════════════════════════════════════════

if command -v ollama &>/dev/null; then
    log_info "Ollama détecté — démarrage..."
    sudo systemctl enable --now ollama 2>/dev/null || true
    log_success "Ollama démarré"
else
    log_warn "Ollama non installé — installez-le pour les embeddings"
    log_warn "  curl -fsSL https://ollama.ai/install.sh | sh"
fi

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION DU FIREWALL
# ═══════════════════════════════════════════════════════════════════════════════

log_info "Configuration du firewall..."

# Ouvrir les ports nécessaires
sudo ufw allow $QDRANT_PORT/tcp 2>/dev/null || true   # Qdrant
sudo ufw allow $RAG_PORT/tcp 2>/dev/null || true      # RAG Server
sudo ufw allow $RUST_PORT/tcp 2>/dev/null || true     # Rust Core
sudo ufw allow $OLLAMA_PORT/tcp 2>/dev/null || true   # Ollama

log_success "Firewall configuré"

# ═══════════════════════════════════════════════════════════════════════════════
# CRÉATION DU FICHIER DE CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

log_info "Création de la configuration..."

mkdir -p "$INSTALL_DIR/config"

cat > "$INSTALL_DIR/config/gaia.minipc.json" << EOF
{
    "device": "mini-pc",
    "role": "rag",
    "ip": "$MINI_PC_IP",
    "hostname": "$(hostname)",
    "ports": {
        "qdrant": $QDRANT_PORT,
        "rag_server": $RAG_PORT,
        "rust_core": $RUST_PORT,
        "ollama": $OLLAMA_PORT
    },
    "network": {
        "pc_puissance": "10.0.0.1",
        "mini_pc": "10.0.0.2",
        "tablette": "10.0.0.10",
        "iphone": "10.0.0.11"
    },
    "ollama": {
        "url": "http://localhost:$OLLAMA_PORT",
        "embedding_model": "nomic-embed-text:latest",
        "chat_model": "qwen3:14b"
    },
    "qdrant": {
        "url": "http://localhost:$QDRANT_PORT",
        "collection": "gaia_rag"
    },
    "rust_core": {
        "url": "http://localhost:$RUST_PORT",
        "role": "rag"
    }
}
EOF

log_success "Configuration créée : $INSTALL_DIR/config/gaia.minipc.json"

# ═══════════════════════════════════════════════════════════════════════════════
# DÉMARRAGE DES SERVICES
# ═══════════════════════════════════════════════════════════════════════════════

log_info "Démarrage des services..."

# Démarrer le Rust Core
sudo systemctl start gaia-rust.service

# Vérifier que tout fonctionne
echo ""
log_info "Vérification des services..."

# Qdrant
if curl -s http://localhost:$QDRANT_PORT/health &>/dev/null; then
    log_success "Qdrant (port $QDRANT_PORT) — OK"
else
    log_warn "Qdrant (port $QDRANT_PORT) — En cours de démarrage..."
fi

# RAG Server
if curl -s http://localhost:$RAG_PORT/health &>/dev/null; then
    log_success "RAG Server (port $RAG_PORT) — OK"
else
    log_warn "RAG Server (port $RAG_PORT) — En cours de démarrage..."
fi

# Rust Core
if curl -s http://localhost:$RUST_PORT/health &>/dev/null; then
    log_success "Rust Core (port $RUST_PORT) — OK"
else
    log_warn "Rust Core (port $RUST_PORT) — En cours de démarrage..."
fi

# ═══════════════════════════════════════════════════════════════════════════════
# RÉSUMÉ
# ═══════════════════════════════════════════════════════════════════════════════

echo ""
echo "═══════════════════════════════════════════════════════════════════════════════"
echo "  ✅ Configuration terminée !"
echo "═══════════════════════════════════════════════════════════════════════════════"
echo ""
echo "  📁 Installation :     $INSTALL_DIR"
echo "  🦀 Rust Core :        /opt/gaia-rust-core/gaia-rust-core"
echo "  📊 Qdrant :           http://localhost:$QDRANT_PORT"
echo "  🔍 RAG Server :      http://localhost:$RAG_PORT"
echo "  ⚡ Rust Core :       http://localhost:$RUST_PORT"
echo "  🤖 Ollama :           http://localhost:$OLLAMA_PORT"
echo ""
echo "  📋 Commandes utiles :"
echo "    sudo systemctl status gaia-rust    # Statut Rust Core"
echo "    docker compose logs -f             # Logs Qdrant + RAG"
echo "    curl http://localhost:$RUST_PORT/health    # Test Rust Core"
echo ""
echo "  🌐 Depuis le PC-Puissance (10.0.0.1) :"
echo "    curl http://$MINI_PC_IP:$RUST_PORT/health"
echo "    curl http://$MINI_PC_IP:$RAG_PORT/health"
echo ""
echo "═══════════════════════════════════════════════════════════════════════════════"
echo ""
