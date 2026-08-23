#!/usr/bin/env bash
# Setup Codespace Gaia-Supervisor — Rust + Tauri deps + outils.
# Exécuté automatiquement à la création du codespace (postCreateCommand).
set -euo pipefail

echo "=== 1/4 Dépendances système Tauri (GTK/webkit) ==="
sudo apt-get update -qq
sudo apt-get install -y -qq \
  libwebkit2gtk-4.1-dev libgtk-3-dev libayatana-appindicator3-dev \
  librsvg2-dev libssl-dev build-essential curl wget file libxdo-dev zstd jq

echo "=== 2/4 Rust stable ==="
if ! command -v cargo >/dev/null; then
  curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
fi
source "$HOME/.cargo/env" 2>/dev/null || true
rustup component add rustfmt clippy 2>/dev/null || true

echo "=== 3/4 opencode CLI + ollama client ==="
npm install -g opencode-ai@latest >/dev/null 2>&1 || echo "(opencode skip)"
curl -fsSL https://github.com/ollama/ollama/releases/latest/download/ollama-linux-amd64.tar.zst -o /tmp/o.tgz \
 && mkdir -p /tmp/oll && tar --use-compress-program=unzstd -xf /tmp/o.tgz -C /tmp/oll \
 && find /tmp/oll -type f -name ollama -exec mv {} "$HOME/.cargo/bin/" \; \
 && chmod +x "$HOME/.cargo/bin/ollama" || echo "(ollama cli skip)"

echo "=== 4/4 Préchauffage cache cargo (tests workspace) ==="
cd "$(dirname "$0")/.."
cargo fetch --manifest-path rust/Cargo.toml || true
cargo fetch --manifest-path desktop/src-tauri/Cargo.toml || true

echo "✅ Codespace prêt : cargo $(cargo --version 2>/dev/null || echo '?')"
