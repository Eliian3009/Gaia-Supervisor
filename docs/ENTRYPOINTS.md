# Entrypoints Gaia-OS

## Chemin recommandé (production Windows)

```bat
Lancer-GaiaOpal.bat
  → gaia_opal_run.py        (crash_guard, venv, logs, HiDPI)
  → os.py native            (kernel.boot_os → Gaia-OS Ready)
  → gaia_opal.py            (GaiaOpalWindow PyQt6)
```

Alternative directe (développement) :

```bat
set GAIA_BASE=%CD%
python gaia_opal.py
```

Checklist gate A : `Lancer-Checklist-V1.2.0.bat`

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
