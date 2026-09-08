#!/bin/bash
# ═══════════════════════════════════════════════════════════════════════════════
# Gaia-Opal — Script de configuration automatique pour la Tablette (Omarchy)
# ═══════════════════════════════════════════════════════════════════════════════
#
# Ce script configure automatiquement la tablette à partir des informations
# stockées dans le dépôt GitHub Gaia-Supervisor.
#
# Usage :
#   curl -sSL https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/main/deploy/tablette/setup.sh | bash
#   ou
#   wget -qO- https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/main/deploy/tablette/setup.sh | bash
#
# Prérequis :
#   - Omarchy (Arch Linux) installé
#   - Connexion internet (WiFi)
#   - Accès sudo
#
# ═══════════════════════════════════════════════════════════════════════════════

set -e

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

REPO_URL="https://github.com/Eliian3009/Gaia-Supervisor.git"
INSTALL_DIR="/opt/gaia-supervisor"
TABLETTE_IP="10.0.0.10"
MINI_PC_IP="10.0.0.2"
PC_PUISSANCE_IP="10.0.0.1"
GAIA_OS_PORT=8080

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
echo "  📱 Gaia-Opal — Configuration automatique Tablette"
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
    curl \
    wget \
    base-devel \
    openssl \
    pkg-config \
    2>/dev/null || true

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
# CONFIGURATION GAIA-OS (Interface Tactile)
# ═══════════════════════════════════════════════════════════════════════════════

log_info "Configuration de Gaia-OS pour tablette..."

# Créer le fichier de configuration tablette
mkdir -p "$INSTALL_DIR/config"

cat > "$INSTALL_DIR/config/gaia.tablette.json" << EOF
{
    "device": "tablette",
    "role": "display",
    "ip": "$TABLETTE_IP",
    "hostname": "$(hostname)",
    "display": {
        "type": "touchscreen",
        "orientation": "landscape",
        "resolution": "auto",
        "dpi_scale": 1.5
    },
    "ports": {
        "gaia_os": $GAIA_OS_PORT
    },
    "network": {
        "pc_puissance": "$PC_PUISSANCE_IP",
        "mini_pc": "$MINI_PC_IP",
        "tablette": "$TABLETTE_IP",
        "iphone": "10.0.0.11"
    },
    "services": {
        "calendar": true,
        "weather": true,
        "news": true,
        "creations_gallery": true
    },
    "backend": {
        "mini_pc_url": "http://$MINI_PC_IP:8080",
        "rag_server_url": "http://$MINI_PC_IP:8000"
    }
}
EOF

log_success "Configuration créée : $INSTALL_DIR/config/gaia.tablette.json"

# ═══════════════════════════════════════════════════════════════════════════════
# INSTALLATION DES DÉPENDANCES PYTHON
# ═══════════════════════════════════════════════════════════════════════════════

log_info "Installation des dépendances Python..."

# Créer un venv pour la tablette
cd "$INSTALL_DIR"
python -m venv .venv-tablette
source .venv-tablette/bin/activate

pip install --upgrade pip
pip install -r requirements.txt

log_success "Dépendances Python installées"

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION DU FIREWALL
# ═══════════════════════════════════════════════════════════════════════════════

log_info "Configuration du firewall..."

# Ouvrir le port Gaia-OS
sudo ufw allow $GAIA_OS_PORT/tcp 2>/dev/null || true

log_success "Firewall configuré"

# ═══════════════════════════════════════════════════════════════════════════════
# CRÉATION DU SERVICE SYSTEMD
# ═══════════════════════════════════════════════════════════════════════════════

log_info "Création du service systemd..."

sudo tee /etc/systemd/system/gaia-tablette.service > /dev/null << EOF
[Unit]
Description=Gaia-OS Tablette (Calendrier/Météo/Nouvelles)
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$INSTALL_DIR
ExecStart=$INSTALL_DIR/.venv-tablette/bin/python gaia_tablet.py
Restart=on-failure
RestartSec=5
Environment="GAIA_TABLET_MODE=1"
Environment="GAIA_CONFIG=$INSTALL_DIR/config/gaia.tablette.json"

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable gaia-tablette.service

log_success "Service systemd créé"

# ═══════════════════════════════════════════════════════════════════════════════
# DÉMARRAGE DU SERVICE
# ═══════════════════════════════════════════════════════════════════════════════

log_info "Démarrage du service..."

sudo systemctl start gaia-tablette.service

# Vérifier que tout fonctionne
echo ""
log_info "Vérification des services..."

# Gaia-OS
if curl -s http://localhost:$GAIA_OS_PORT/health &>/dev/null; then
    log_success "Gaia-OS (port $GAIA_OS_PORT) — OK"
else
    log_warn "Gaia-OS (port $GAIA_OS_PORT) — En cours de démarrage..."
fi

# ═══════════════════════════════════════════════════════════════════════════════
# RÉSUMÉ
# ═══════════════════════════════════════════════════════════════════════════════

echo ""
echo "═══════════════════════════════════════════════════════════════════════════════"
echo "  ✅ Configuration terminée !"
echo "═══════════════════════════════════════════════════════════════════════════════"
echo ""
echo "  📱 Installation :     $INSTALL_DIR"
echo "  📁 Config :           $INSTALL_DIR/config/gaia.tablette.json"
echo "  🌐 Gaia-OS :          http://localhost:$GAIA_OS_PORT"
echo ""
echo "  📋 Commandes utiles :"
echo "    sudo systemctl status gaia-tablette    # Statut Gaia-OS"
echo "    sudo journalctl -u gaia-tablette -f    # Logs"
echo ""
echo "  🌐 Depuis le PC-Puissance ($PC_PUISSANCE_IP) :"
echo "    curl http://$TABLETTE_IP:$GAIA_OS_PORT/health"
echo ""
echo "  🌐 Depuis le Mini-PC ($MINI_PC_IP) :"
echo "    curl http://$TABLETTE_IP:$GAIA_OS_PORT/health"
echo ""
echo "═══════════════════════════════════════════════════════════════════════════════"
echo ""
