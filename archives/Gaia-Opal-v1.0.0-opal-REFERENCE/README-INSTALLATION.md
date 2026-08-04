# Gaia-Opal — Installation et utilisation

## Lancement

- **Utilisateur** : double-clic sur `Gaia-Opal.exe` (amorce kernel + interface, sans page web).
- **Développeur** : `python gaia_opal.py` depuis la racine du dépôt.

## Colonnes de l'interface

| Colonne | Contenu |
|---------|---------|
| Gauche | Modules (Réseau, Vision, Chat, 3D, …) |
| Centre | Contenu du module actif |
| Droite | **État permanent** : CPU/RAM/GPU, nœuds Mini-PC, Wi-Fi/BT, caméras, USB |

## Réseau — simulation vs matériel réel

Dans le module **Réseau** :

- **Mode simulation (dev)** : données fictives locales (`state/network_sim.json`), Trust=0.
- **Matériel réel** : commandes Windows (`netsh`, Bluetooth).
- **Forcer** : contourne les garde-fous avec confirmation ; en cas d'échec, un patch de récupération tente rescan → déconnexion → fallback SIM documenté.

Défaut : simulation si aucun Wi-Fi Windows détecté.

## Données (`gaia.json`)

```json
{
  "base": "D:\\Gaia",
  "node_pc_ip": "10.0.0.1",
  "node_minipc_ip": "10.0.0.2"
}
```

## Courriel v1.0

- Brouillons locaux (Trust=0).
- Envoi SMTP optionnel si configuré dans `gaia.json` — toujours avec confirmation.
- OAuth Microsoft : prévu v1.1.

## Serveur web legacy `:8001`

Désactivé par défaut. Escape dev :

```bat
set GAIA_ALLOW_WEB=1
python supervisor.py
```

## Rebuild EXE + MSI

```bat
pyinstaller build_opal.spec
iscc installer\gaia_opal.iss
```

Sources lisibles installées dans `GaiaOpal-Sources\` à côté de l'exécutable.
