---
name: wifi-force
description: Connexion Wi-Fi avec forçage Trust=0. Utiliser quand scan/connect Wi-Fi, SSID absent, mot de passe manquant, ou force=true. Ouvre l'app Réseau et exige confirmation humaine + jeton HMAC.
license: local-offline
compatibility: Gaia-OS offline; modules/network_devices.py
metadata:
  author: gaia
  app: network
  tools: wifi_scan wifi_connect wifi_disconnect
---

# Wi-Fi force (Trust=0)

## Étapes

1. Ouvrir l'app **Réseau** (Opal) ou appeler `wifi_scan`.
2. Sélectionner le SSID.
3. Si `needs_confirm` : dialogue d'avertissement utilisateur.
4. Si `force=true` : émettre `confirm_token` via `core.confirm_tokens.issue_token("wifi_force", ssid)` puis `wifi_connect(..., force=True, confirm_token=...)`.
5. Ne jamais forcer depuis le Terminal Opal sans UI.

## Interdit

- Succès SIM silencieux après échec Windows netsh.
- `force=true` sans jeton HMAC.
