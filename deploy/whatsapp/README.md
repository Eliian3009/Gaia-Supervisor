# WhatsApp — canal chat seulement

Surface produit **6**. Ce n’est **pas** l’iPhone (`deploy/iphone/`) et **pas les 34 apps** Gaia-Opal.

## Contrat

Module : `modules/whatsapp_chat.py`

| | |
|---|---|
| Surface | `chat` uniquement |
| Envoi réel | **interdit** sans config **et** `GAIA_WHATSAPP_SEND=1` |
| Credentials | **jamais** dans git — env / `gaia.json` local hors dépôt |
| Trust=0 | pas de broadcast, pas d’outils, pas de suite d’apps |

Variables (hors git) :

```bash
export WHATSAPP_ACCESS_TOKEN=   # jeton Cloud API, pas dans le dépôt
export WHATSAPP_PHONE_NUMBER_ID=
export WHATSAPP_VERIFY_TOKEN=
export GAIA_WHATSAPP_SEND=1     # requis en plus de la config pour un POST réel
```

Sans ces valeurs, `send_text` renvoie `{"ok": false, "error": "whatsapp non configuré …"}` et **aucun** HTTP n’est émis.

Webhook (à brancher plus tard derrière un tunnel local, pas une expo publique par défaut) : vérification `hub.verify_token` + parse des messages texte.

## Hors scope

- Les 34 apps PyQt6
- Pentest Hub, RAG UI, caméra
- Credentials ou exemples de jetons
