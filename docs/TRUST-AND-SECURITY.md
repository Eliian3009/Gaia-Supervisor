# Trust=0 et sécurité

## Principe Trust=0

Aucune action **sortante** ou **irréversible** sans consentement humain explicite dans l'UI :

- Envoi de courriel
- Connexion Wi‑Fi forcée (SSID inconnu, sans mot de passe)
- Appairage / sync Bluetooth forcé
- Actions réseau « Forcer »

Mécanisme : `core/confirm_tokens.py` — jetons HMAC à usage unique émis après `QMessageBox` Oui.

---

## Flux type (courriel)

1. Utilisateur crée un **brouillon** (local, toujours OK)
2. Clic « Envoyer » → dialogue de confirmation
3. Si Oui → `issue_token("confirm_send", draft_id)`
4. `call_tool("confirm_send", confirm_token=…)` vérifie le jeton puis envoie

---

## Réseau

| Action | Trust=0 |
|--------|---------|
| Scan Wi‑Fi / BT | OK (lecture) |
| Connecter WPA sans mdp | `needs_confirm` |
| Forcer | Dialogue + jeton + recovery si échec |

Modules : `modules/network_devices.py`, `modules/bluetooth_devices.py`, `modules/network_force_recovery.py`

---

## Exception : Autopilot

Le chemin **`modules/agent_loop.py`** (policy `autonomous`) peut bypasser les confirms **uniquement** pour les objectifs en file Autopilot.

- Kill-switch : `GAIA_AUTOPILOT=0`
- Chat / Terminal manuels : **toujours** Trust=0

---

## Intégrations (tiers de confiance)

Voir `docs/INTEGRATIONS.md` :

| Tier | Exemples |
|------|----------|
| `safe` | Lecture locale, SIM |
| `manual_trust0` | Actions réseau, mail |
| `autopilot_only` | Déploiement SIM, fleet |

---

## Autres garde-fous

| Mécanisme | Fichier |
|-----------|---------|
| Path traversal | `core/security_utils.safe_join()` |
| Audit code | `python os.py audit` (Gaialyzer) |
| Env guard (cv2) | `core/env_guard.py` |
| Supervisor web off | `GAIA_ALLOW_WEB` dans `supervisor.py` |
| Identifiants mail | AES-GCM local — jamais en clair dans le dépôt |

---

## Philosophie

100 % **défensif** — jamais offensif. Offline-first. Aucun secret dans le code source.
