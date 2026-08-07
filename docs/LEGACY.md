# Legacy — composants dépréciés

**v1.2** — stubs racine supprimés · Entry actif : **`gaia_opal.py`** / **`Gaia-Opal-<version>.exe`**

---

## Fichiers retirés (v1.2)

| Fichier | Ancien rôle | Remplacement |
|---------|-------------|--------------|
| `gaia_app.py` | App bureau + serveur web embarqué | `gaia_opal.py` |
| `gaia_opal_panels.py` | Panneaux monolithiques | `apps/*/panel.py` |
| `ui/main_window.py` | Shell 6 panneaux ActivityBar | `gaia_opal.py` + `apps/registry.py` |

Code complet : `legacy/archived/*_full.py`

| Fichier | Ancien rôle | Statut |
|---------|-------------|--------|
| `supervisor.py` | API FastAPI + UI web :8001 | Optionnel si `GAIA_ALLOW_WEB=1` |

Voir aussi : `legacy/README.md`, `ui/DEPRECATED.md`

---

## Scripts legacy

| Script | Problème | Alternative |
|--------|----------|-------------|
| `start_gaia.bat` | `D:\Gaia` en dur, démarre `:8001` puis UI | `Lancer-GaiaOpal.bat` |
| `Lancer-Supervisor.bat` | Pas de `GAIA_ALLOW_WEB=1` → refus | `set GAIA_ALLOW_WEB=1` puis lancer |
| `build_exe.spec` | Ancien build `gaia_app` | `build_opal.spec` |

---

## Mode web (escape dev)

```bat
set GAIA_ALLOW_WEB=1
python supervisor.py
```

Par défaut le garde-fou dans `supervisor.py` **bloque** le démarrage.

`os.py start` ou `os.py web` lance aussi uvicorn — usage développement uniquement.

---

## Migration développeur

```python
# Ancien
from ui.main_window import GaiaOpalWindow
python gaia_app.py

# Actuel
python gaia_opal.py
# ou
python os.py native
```

---

## Archives

Snapshot figé v1.0.0-opal : `archives/REFERENCE-Gaia-Opal-v1.0.0-opal.txt`  
Ne pas modifier les fichiers sous `archives/Gaia-Opal-v1.0.0-opal-REFERENCE/`.
