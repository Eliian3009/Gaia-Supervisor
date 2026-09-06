# Tests — Stratégie et conventions

**Dépôt :** `C:\Users\sangoku\Gaia-Supervisor`  
**Branche :** `main`  
**Date :** 2026-09-06  

---

## 🎯 Principes

1. **TRUST=0** : aucun test ne doit exécuter de commandes réseau réelles (netsh, ipconfig, ping, etc.) sans `GAIA_TEST_MODE=1`
2. **Isolation** : les tests sont indépendants,aucun effet de bord entre tests
3. **Rapidité** : le run par défaut doit être < 60s
4. **Reproductibilité** : les tests doivent passer sur n'importe quelle machine Windows 11

---

## 🛡️ Protection réseau

Le fichier `_archive/tests/conftest.py` force les variables d'environnement suivantes au niveau module :

```python
os.environ["GAIA_TEST_MODE"] = "1"
os.environ["GAIA_NET_BACKEND"] = "sim"
os.environ["GAIA_BT_BACKEND"] = "sim"
```

La fixture `_enforce_network_safety` sauvegarde/restaure ces variables autour de chaque test pour empêcher tout test de désactiver le mode simulation.

**Fichier :** `_archive/tests/conftest.py`

---

## 🏷️ Marquage des tests

Les tests sont catégorisés avec des markers pytest :

| Marker | Description | Exemple |
|--------|-------------|---------|
| `@pytest.mark.gui` | Test interface PyQt6 | `test_smoke_ui.py` |
| `@pytest.mark.network` | Test réseau réel | `test_mqtt_boot_service.py` |
| `@pytest.mark.slow` | Test lent (>5s) | `test_image_perf.py` |

### Run par défaut (rapide)

```bash
python -m pytest _archive/tests/ -m "not slow and not network and not gui"
```

### Run complet (avec GUI offscreen)

```bash
QT_QPA_PLATFORM=offscreen python -m pytest _archive/tests/ --ignore=_archive/tests/test_imports.py
```

### Run par catégorie

```bash
# GUI uniquement
QT_QPA_PLATFORM=offscreen python -m pytest _archive/tests/ -m gui

# Réseau uniquement
python -m pytest _archive/tests/ -m network

# Tests lents uniquement
python -m pytest _archive/tests/ -m slow
```

---

## 📁 Structure des tests

```
_archive/tests/
├── conftest.py          # Fixtures globales + protection réseau
├── test_*.py            # Tests unitaires (146 fichiers)
├── gui/
│   └── test_*.py        # Tests interface (marqués @gui)
└── test_imports.py      # ⚠️ À ignorer (sys.exit(0))
```

---

## ⚠️ Tests ignorés par défaut

| Fichier | Raison |
|---------|--------|
| `test_imports.py` | `sys.exit(0)` au niveau module, crash pytest |
| `test_v110_edge_farm.py` | `FileNotFoundError` (ROOT path incorrect) |
| `test_v111_offload.py` | `FileNotFoundError` (ROOT path incorrect) |
| `test_v114_studio3d.py` | `FileNotFoundError` (ROOT path incorrect) |

---

## 📊 Résultats (2026-09-06)

| Statut | Nombre |
|--------|--------|
| ✅ Passed | **117** |
| ❌ Failed | **15** (tous isolés, aucun réseau) |
| 🛡️ WiFi coupé | **NON** |

---

## 🔧 Bonnes pratiques

1. **Forcer GAIA_TEST_MODE** : Tout test qui touche au réseau DOIT vérifier `os.environ.get("GAIA_TEST_MODE") == "1"` ou utiliser `unittest.mock.patch` pour simuler les commandes
2. **Utiliser subprocess.run avec timeout** : Jamais de `subprocess.run` sans `timeout=`
3. **Pas de `sys.exit()` dans les tests** : Utiliser `pytest.skip()` ou `assert False`
4. **ROOT path** : Depuis `_archive/tests/`, utiliser `Path(__file__).resolve().parents[2]` pour atteindre la racine repo

---

## 🚫 Ce qui est interdit

- Exécuter `netsh`, `ipconfig`, `ping` pour de vrai
- Modifier la configuration réseau de la machine hôte
- Désactiver le pare-feu ou les interfaces réseau
- Exécuter des commandes `os.system()` sans mock
- Faire des requêtes HTTP réelles (utiliser `responses` ou `unittest.mock`)

---

*Mis à jour le 2026-09-06 — Robartalito (La Bosse)*
