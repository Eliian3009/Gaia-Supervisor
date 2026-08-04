# Legacy Gaia-Supervisor / Gaia-Opal

Fichiers conservés pour compatibilité et référence. **Suppression prévue en v1.1** une fois la migration validée sur Windows.

## Entry point actif (v1.0.0-opal)

| Fichier | Description |
|---------|-------------|
| **`gaia_opal.py`** | UI native 3 colonnes, 21 apps, boot kernel, **sans** web :8001 par défaut |
| **`build_opal.spec`** | Build PyInstaller → `Gaia-Opal.exe` |

## Candidats suppression v1.1

| Fichier | Rôle historique | Remplacement |
|---------|-----------------|--------------|
| **`gaia_app.py`** | App bureau autonome (HUD cube, onglets, serveur FastAPI embarqué) | `gaia_opal.py` |
| **`gaia_opal_panels.py`** | Panneaux monolithiques (Camera, Voice, Agenda, …) | `apps/*/panel.py` + `ui/panels/` |
| **`supervisor.py`** | API FastAPI + UI web (port 8001) | Kernel + apps natives ; web uniquement si `GAIA_ALLOW_WEB=1` |

## Racine des données (`GAIA_BASE`)

Ordre de détection (`core/gaia_common.py`) :

1. Variable d'environnement **`GAIA_BASE`**
2. Racine du dépôt (si `gaia_opal.py` ou `os.py` présents)
3. Sous Windows : **`%SystemDrive%\Gaia`** si le dossier existe (ex. `C:\Gaia`)
4. Override Windows : **`GAIA_BASE_WINDOWS`**

Plus de chemin `D:\Gaia` codé en dur dans la config centrale.

## Scripts de lancement legacy

| Script | Statut |
|--------|--------|
| `Lancer-Supervisor.bat` | Web API — nécessite `GAIA_ALLOW_WEB=1` |
| `python gaia_app.py` | Déprécié — émet `DeprecationWarning` |

## Avant suppression v1.1

- [ ] Vérifier qu'aucun raccourci / MSI ne pointe vers `gaia_app.py`
- [ ] Confirmer que `supervisor.py` n'est requis que pour le mode web optionnel
- [ ] Archiver ce README dans `archives/` avec le tag de release
