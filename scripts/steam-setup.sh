#!/usr/bin/env bash
# Configuration idempotente gaming + runtime Gaia pour Nobara/Fedora.
# --plan affiche les actions sans modifier la machine.
set -euo pipefail

MODE="apply"
if [[ "${1:-}" == "--plan" ]]; then
  MODE="plan"
elif [[ $# -gt 0 ]]; then
  printf 'Usage: %s [--plan]\n' "$0" >&2
  exit 2
fi

PACKAGES=(
  steam
  mangohud
  vulkan-tools
  gamemode
  python3
  python3-pip
  git
  ffmpeg
)
HEROIC_APP="com.heroicgameslauncher.hgl"

print_plan() {
  printf '%s\n' 'Plan Nobara/Fedora Gaia:'
  printf '  sudo dnf install -y'
  printf ' %q' "${PACKAGES[@]}"
  printf '\n'
  printf '%s\n' '  flatpak install -y flathub com.heroicgameslauncher.hgl'
  printf '%s\n' '  systemctl --user enable --now pipewire.service'
  printf '%s\n' '  Le mini-PC delegue Ollama au PC-Puissance via la configuration Gaia.'
}

if [[ "$MODE" == "plan" ]]; then
  print_plan
  exit 0
fi

if [[ ! -r /etc/os-release ]]; then
  printf '%s\n' 'Erreur: /etc/os-release introuvable.' >&2
  exit 1
fi
# shellcheck disable=SC1091
source /etc/os-release
DISTRO="${ID:-unknown}"
LIKE="${ID_LIKE:-}"
if [[ "$DISTRO" != "nobara" && "$DISTRO" != "fedora" && "$LIKE" != *"fedora"* ]]; then
  printf 'Erreur: distribution non prise en charge (%s). Utilisez --plan pour inspecter.\n' "$DISTRO" >&2
  exit 1
fi

if (( EUID == 0 )); then
  SUDO=()
elif command -v sudo >/dev/null 2>&1; then
  SUDO=(sudo)
else
  printf '%s\n' 'Erreur: sudo absent et session non-root.' >&2
  exit 1
fi

"${SUDO[@]}" dnf install -y "${PACKAGES[@]}"

if command -v flatpak >/dev/null 2>&1; then
  if ! flatpak remote-list --columns=name | grep -Fxq flathub; then
    flatpak remote-add --if-not-exists flathub https://flathub.org/repo/flathub.flatpakrepo
  fi
  if ! flatpak info "$HEROIC_APP" >/dev/null 2>&1; then
    flatpak install -y flathub "$HEROIC_APP"
  fi
else
  printf '%s\n' 'Avertissement: Flatpak absent; Heroic non installe.' >&2
fi

if systemctl --user list-unit-files pipewire.service >/dev/null 2>&1; then
  systemctl --user enable --now pipewire.service
fi

printf '%s\n' 'Configuration Nobara/Fedora Gaia terminee.'
