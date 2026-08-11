#!/usr/bin/env bash
# install-git-hooks.sh — installe les hooks git Gaia (pre-push V141).
# Copie scripts/pre-push -> .git/hooks/pre-push et rend exécutable.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
HOOKS_DIR="$ROOT/.git/hooks"

for hook in pre-push; do
    src="$ROOT/scripts/$hook"
    if [ ! -f "$src" ]; then
        echo "ERREUR: $src introuvable"
        exit 1
    fi
    # Ne pas écraser un hook existant sans backup
    dst="$HOOKS_DIR/$hook"
    if [ -f "$dst" ] && ! cmp -s "$src" "$dst"; then
        cp "$dst" "$dst.bak.$(date +%s)"
        echo "backup: $dst.bak"
    fi
    cp "$src" "$dst"
    chmod +x "$dst"
    echo "hook installé: $dst"
done
echo "OK — hooks Gaia prêts."
