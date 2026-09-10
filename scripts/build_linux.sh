#!/bin/bash
# build_linux.sh - Compile gaia-network pour Linux (Omarchy, Ubuntu, Fedora, etc.)
# À exécuter sur le mini-PC ou toute machine Linux avec Rust installé

set -e

echo "=== Build gaia-network pour Linux ==="

# Vérifier Rust
if ! command -v cargo &> /dev/null; then
    echo "Installation de Rust..."
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
    source "$HOME/.cargo/env"
fi

# Aller dans le dossier rust
cd "$(dirname "$0")/../rust"

# Compiler
cargo build --release -p gaia-network

# Copier la bibliothèque
cp target/release/libgaia_network.so ../modules/ 2>/dev/null || \
cp target/release/libgaia_network.dylib ../modules/ 2>/dev/null || \
echo "Bibliothèque compilée dans target/release/"

echo "=== Build terminé ==="
ls -lh target/release/libgaia_network.*
