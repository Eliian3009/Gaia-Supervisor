# Entrypoints Gaia-OS

## Chemin recommandé (production)

```bat
Lancer-GaiaOpal.bat
  → GAIA_BASE = racine dépôt
  → pythonw os.py native
      → kernel.boot_os()
      → subprocess gaia_opal.py
```

Alternative directe (développement) :

```bat
set GAIA_BASE=%CD%
python gaia_opal.py
```

## Commandes `os.py`

| Commande | Effet |
|----------|-------|
| `native` | Boot kernel + UI PyQt6 uniquement |
| `web` | Boot kernel + uvicorn :8001 |
| `start` | Boot kernel + web + native |
| `audit` | Gaialyzer (sans boot) |
| `status` | État kernel / API |
| `stop` | Arrêt |

## Règles d'import

1. `import bootstrap` en **premier** (sys.path : repo, `core/`, `modules/`)
2. **Ne jamais** ajouter `kernel/` au `PYTHONPATH` (ombre `kernel/kernel.py`)
3. `apps/base.py` retire `kernel/` du path si nécessaire
4. Config : `gaia_common.GAIA_BASE` — pas de chemins absolus en dur

## Interdit en usage normal

- Lancer `supervisor.py` sans `GAIA_ALLOW_WEB=1`
- Importer `ui.main_window` depuis le shell actif
- `PYTHONPATH` contenant `.../kernel` ou venv Hermes

## Boot kernel dans `gaia_opal.py`

`gaia_opal.py` appelle `_boot_kernel()` → `kernel.boot_os()` au démarrage UI.  
Via `os.py native`, le kernel peut déjà être booté ; l'appel est idempotent.

## Web legacy

```bat
set GAIA_ALLOW_WEB=1
python supervisor.py
```

Voir [`LEGACY.md`](LEGACY.md).

## Documentation

- [`GETTING-STARTED.md`](GETTING-STARTED.md)
- [`ARCHITECTURE.md`](ARCHITECTURE.md)
