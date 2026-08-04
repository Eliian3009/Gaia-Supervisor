# OAuth Microsoft — guide v1.1

*Squelette livré en avance de la validation v1.0.1 Windows. Activation **désactivée par défaut**.*

## Objectif v1.1

Remplacer (ou compléter) SMTP par **Microsoft Graph** pour Outlook / Microsoft 365 :

1. Connexion **device code + QR** (`modules/oauth_qr.py`)
2. Token stocké **chiffré** (keyring / DPAPI / AES — jamais en clair)
3. Envoi via `POST /v1.0/me/sendMail` (`modules/oauth_graph.py`)
4. **Trust=0** : `confirm_send` + jeton HMAC avant tout envoi réseau

---

## Activation (aperçu développeur)

### 1. Azure AD — application

1. [Portail Azure](https://portal.azure.com) → **Inscriptions d'applications** → Nouvelle application
2. Type : **Applications de bureau et mobiles**
3. Noter le **ID d'application (client)**
4. Autorisations déléguées Microsoft Graph :
   - `Mail.Send`
   - `User.Read`
   - `offline_access`

### 2. Fichier `config/oauth.json`

Copier le modèle du dépôt :

```bat
copy config\oauth.json.example %GAIA_BASE%\config\oauth.json
```

Éditer `{GAIA_BASE}/config/oauth.json` :

```json
{
  "microsoft": "<votre-client-id-azure>"
}
```

> Ne jamais committer ce fichier avec un vrai client_id.

### 3. Dépendances

```bat
pip install requests segno keyring
```

### 4. Feature flag

**Option A — variable d'environnement** (session) :

```bat
set GAIA_OAUTH_UI=1
Lancer-GaiaOpal.bat
```

**Option B — `gaia.json`** (persistant) :

```json
{
  "oauth_ui_enabled": true
}
```

### 5. UI Gaia-Opal

App **Courriel** → onglet **Microsoft (v1.1)** :

| État | Boutons |
|------|---------|
| Flag désactivé | Statut lecture seule |
| Flag activé + `oauth.json` | **Connecter Microsoft…** |
| Connecté | **Révoquer** + squelette Graph |

---

## Outils (ToolRegistry / panneaux)

| Outil | Module | Rôle |
|-------|--------|------|
| `oauth_start` | `oauth_qr.start` | Démarre device code |
| `oauth_poll` | `oauth_qr.poll` | Polling autorisation |
| `oauth_status` | `oauth_qr.status` | État sans exposer tokens |
| `oauth_revoke` | `oauth_qr.revoke` | Suppression token local |
| `graph_status` | `oauth_graph.status` | État Graph v1.1 |
| `graph_send_draft` | `oauth_graph.send_draft` | Envoi brouillon Graph |
| `graph_list_messages` | `oauth_graph.list_messages` | Liste boîte Graph |
| `graph_get_message` | `oauth_graph.get_message` | Détail message |
| `graph_delete_message` | `oauth_graph.delete_message` | Suppression Trust=0 |
| `graph_profile` | `oauth_graph.profile` | Compte connecté |
| `list_messages` | `email_client` (auto Graph ou IMAP) | Liste boîte |
| `get_message` | `email_client` (Graph) | Corps message |
| `delete_message` | `email_client` (auto Graph ou IMAP) | Suppression Trust=0 |

---

## Statut implémentation

| Composant | Statut v1.1 |
|-----------|-------------|
| `sendMail` | ✅ Implémenté |
| `list_messages` (boîte) | ✅ Implémenté |
| `get_message` (détail) | ✅ Implémenté |
| `delete_message` | ✅ Trust=0 |
| `profile` (compte) | ✅ |
| Marquer lu/non lu | 📋 v1.1.1 |
| Répondre / transférer | 📋 v1.2 |
| Pièces jointes | 📋 v1.2 |
| Dossiers personnalisés | 📋 v1.2 |

### Permissions Azure AD (déléguées)

| Permission | Usage |
|------------|--------|
| `Mail.Send` | Envoi |
| `Mail.ReadWrite` | Lecture + suppression |
| `User.Read` | Profil / adresse |
| `offline_access` | Refresh token |

> **Reconnecter** après changement de scopes (`Mail.ReadWrite` ajouté).

### Envoi depuis l'UI

1. Activer `GAIA_OAUTH_UI=1` ou `oauth_ui_enabled: true`
2. Connecter Microsoft (onglet v1.1)
3. Onglet **Brouillon** → créer brouillon → **Confirmer l'envoi…**
4. Si Microsoft connecté : envoi via **Graph** (prioritaire sur SMTP)

---

## Tests

```bat
python -m pytest tests/test_oauth_skeleton.py -q
python -m pytest tests/test_review_fixes.py::test_oauth_store_refuses_plaintext -q
```

---

## Liens

- Checklist terrain : [CHECKLIST-V1.0.1-WINDOWS.md](CHECKLIST-V1.0.1-WINDOWS.md) (section 6.4 placeholder)
- Config générale : [CONFIG.md](CONFIG.md)
- Feuille de route : [FEUILLE-DE-ROUTE.md](../FEUILLE-DE-ROUTE.md) (M1 OAuth)
