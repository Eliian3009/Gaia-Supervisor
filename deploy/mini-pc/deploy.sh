#!/bin/bash
# Déploiement de Gaia-Opal Rust Core sur le mini-PC (Omarchy)
# À exécuter DEPUIS WSL ou un terminal Linux connecté au mini-PC

set -e

MINI_PC_IP="10.0.0.2"
MINI_PC_USER="gaia"
BINARY_PATH="/mnt/c/Users/sangoku/Gaia-Supervisor/rust_core/target/x86_64-unknown-linux-gnu/release/gaia-rust-core"
REMOTE_PATH="/opt/gaia-rust-core"

echo "============================================"
echo "🚀 Déploiement Gaia-Opal Rust Core"
echo "============================================"

# Étape 1 : Vérifier que le binaire existe
if [ ! -f "$BINARY_PATH" ]; then
    echo "❌ Binaire introuvable : $BINARY_PATH"
    echo "   Lancez d'abord : cargo build --release --target x86_64-unknown-linux-gnu"
    exit 1
fi

echo "✅ Binaire prêt : $(ls -lh $BINARY_PATH | awk '{print $5}')"

# Étape 2 : Copie vers le mini-PC
echo ""
echo "📦 Copie vers ${MINI_PC_USER}@${MINI_PC_IP}:${REMOTE_PATH}..."

ssh ${MINI_PC_USER}@${MINI_PC_IP} "sudo mkdir -p ${REMOTE_PATH} && sudo chown ${MINI_PC_USER}:${MINI_PC_USER} ${REMOTE_PATH}"
scp "$BINARY_PATH" ${MINI_PC_USER}@${MINI_PC_IP}:${REMOTE_PATH}/gaia-rust-core
scp gaia-rust.service ${MINI_PC_USER}@${MINI_PC_IP}:/tmp/gaia-rust.service

# Étape 3 : Installation du service systemd
echo ""
echo "🔧 Installation du service systemd..."

ssh ${MINI_PC_USER}@${MINI_PC_IP} << 'EOF'
sudo mv /tmp/gaia-rust.service /etc/systemd/system/gaia-rust.service
sudo systemctl daemon-reload
sudo systemctl enable gaia-rust.service
sudo systemctl start gaia-rust.service
sleep 2
sudo systemctl status gaia-rust.service --no-pager
EOF

# Étape 4 : Vérification
echo ""
echo "🏥 Vérification de santé..."

ssh ${MINI_PC_USER}@${MINI_PC_IP} "curl -s http://localhost:8080/health" && echo "✅ Rust Core opérationnel sur le mini-PC !" || echo "❌ Échec de la vérification"

echo ""
echo "============================================"
echo "✅ Déploiement terminé !"
echo "   IP : http://${MINI_PC_IP}:8080"
echo "   Service : sudo systemctl {start|stop|restart|status} gaia-rust"
echo "============================================"