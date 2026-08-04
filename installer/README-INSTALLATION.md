# Gaia-Opal — Installation et utilisation

*Aligné v1.0.0-opal — doc complète : [`../docs/BUILD-AND-INSTALL.md`](../docs/BUILD-AND-INSTALL.md)*

## Lancement

| Mode | Commande |
|------|----------|
| **Utilisateur** | `Gaia-Opal.exe` ou `Lancer-GaiaOpal.bat` |
| **Développeur** | `set GAIA_BASE=%CD%` puis `python gaia_opal.py` |
| **Avec Ollama** | `Lancer-GaiaOpal-Avec-Ollama.bat` |

L'exécutable PyInstaller s'appelle **`Gaia-Opal.exe`** (dossier `dist/Gaia-Opal/`).

## Interface — 3 colonnes

| Colonne | Contenu |
|---------|---------|
| Gauche | 21 modules (sidebar) |
| Centre | Panneau actif (`apps/*/panel.py`) |
| Droite | État permanent : CPU/RAM/GPU, cluster, Wi‑Fi/BT, USB (`ui/status_column.py`) |

Liste des apps : [`../docs/APPS.md`](../docs/APPS.md)

## Réseau — simulation vs matériel réel

Module **Réseau** (`apps/network/panel.py`) :

- **Mode simulation** : `state/network_sim.json`, Trust=0
- **Matériel réel** : `netsh` / Bluetooth Windows
- **Forcer** : confirmation + recovery automatique

Défaut : simulation si aucun Wi‑Fi Windows détecté.

## Données (`GAIA_BASE`)

Racine configurable — voir [`../docs/CONFIG.md`](../docs/CONFIG.md).

```json
{
  "base": "C:\\Gaia",
  "node_pc_ip": "10.0.0.1",
  "node_minipc_ip": "10.0.0.2",
  "ollama_base": "http://127.0.0.1:11434"
}
```

`Lancer-GaiaOpal.bat` définit `GAIA_BASE` sur le dossier du dépôt.

## Courriel v1.0

- Brouillons locaux (Trust=0)
- SMTP optionnel — confirmation obligatoire
- Onglet **Microsoft (v1.1)** : placeholder OAuth

## Tests GUI

```bat
Lancer-Tests-GUI.bat
```

## Serveur web legacy `:8001`

Désactivé par défaut :

```bat
set GAIA_ALLOW_WEB=1
python supervisor.py
```

## Rebuild EXE + MSI

```bat
pyinstaller build_opal.spec --noconfirm --clean
iscc installer\gaia_opal.iss
```

Sources lisibles : `GaiaOpal-Sources\` à côté de l'installateur.
