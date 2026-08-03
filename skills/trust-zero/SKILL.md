---
name: trust-zero
description: Règles de sécurité Trust=0 Gaia. Utiliser avant toute action sortante (mail, force réseau, shell, module.function). Confirmation humaine obligatoire.
license: local-offline
compatibility: Gaia-OS
metadata:
  author: gaia
  tools: confirm_send wifi_connect
---

# Trust=0

## Règles

1. Pas d'appel cloud / pas de secrets en clair.
2. `confirm_send` : dialogue Mail + jeton HMAC.
3. `force` Wi-Fi/BT : dialogue Network + jeton HMAC.
4. Terminal : refuse `module.function`, `force`, `confirm_send`.
5. `apps/base.call_tool` : allowlist uniquement (pas d'import arbit).

## Réflexe Ga-ia

Proposers l'action, attendre confirmation, puis exécuter l'outil autorisé.
