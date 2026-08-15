#!/usr/bin/env bash
# Sync obra/superpowers skills into .cursor/skills/superpowers/
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$ROOT/.cursor/skills/superpowers"
TMP="${TMPDIR:-/tmp}/superpowers-skills-sync"
REF="${SUPERPOWERS_REF:-main}"

rm -rf "$TMP"
git clone --depth 1 --branch "$REF" https://github.com/obra/superpowers.git "$TMP"

mkdir -p "$DEST"
for skill in "$TMP"/skills/*/; do
  name="$(basename "$skill")"
  rm -rf "$DEST/$name"
  cp -r "$skill" "$DEST/$name"
done

VER="$(jq -r '.version // "unknown"' "$TMP/.cursor-plugin/plugin.json" 2>/dev/null || echo unknown)"
DATE="$(date -u +%Y-%m-%d)"
cat > "$DEST/VERSION" <<EOF
source=https://github.com/obra/superpowers
version=$VER
ref=$REF
synced=$DATE
EOF

rm -rf "$TMP"
echo "OK: superpowers $VER ($REF) -> $DEST ($(find "$DEST" -name SKILL.md | wc -l) skills)"
