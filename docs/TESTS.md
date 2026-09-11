# Tests — Stratégie et conventions

**Dépôt :** Gaia-Supervisor  
**Suite réelle :** `tests/` (pas `_archive/tests/`)  
**Config pytest :** `pyproject.toml` (`testpaths = ["tests"]`)

---

## Principes

1. **TRUST=0** : aucun test ne doit exécuter de commandes réseau réelles (netsh, ipconfig, ping, etc.) sans `GAIA_TEST_MODE=1`
2. **Isolation** : `tests/conftest.py` force `GAIA_TEST_MODE=1`, `GAIA_NET_BACKEND=sim`, `GAIA_BT_BACKEND=sim`
3. **GUI** : tests PyQt6 marqués `@pytest.mark.gui` — `QT_QPA_PLATFORM=offscreen`

---

## Commandes

### Smoke imports (sans lancer l'UI)

```bash
python -m tests.test_imports
```

### Run CI (rapide, hors slow/network)

```bash
QT_QPA_PLATFORM=offscreen GAIA_SIM=1 python -m pytest tests/ -q --tb=short -m "not slow and not network"
```

### GUI offscreen

```bash
QT_QPA_PLATFORM=offscreen python -m pytest tests/gui -m gui
```

`GAIA_SKIP_GUI_TESTS=1` ignore les tests GUI.

---

## Structure

```
tests/
├── conftest.py          # Fixtures + protection réseau SIM
├── test_imports.py      # Smoke imports (script + pytest)
├── test_*.py            # Unitaires / contrats
├── gui/                 # Tests interface (marqués @gui)
├── network/             # Tests réseau (marqués @network)
├── unit/                # Tests unitaires ciblés
└── requirements-test.txt
```

Les markers `gui`, `network` et `slow` sont déclarés dans `pyproject.toml`.

Faits réseau (IPs installateur, ports 15050 vs 8701, DEFAULTS Qdrant/MQTT) : `tests/test_network_config_facts.py`.

---

## Protection réseau

`tests/conftest.py` force au chargement :

```python
os.environ["GAIA_TEST_MODE"] = "1"
os.environ["GAIA_NET_BACKEND"] = "sim"
os.environ["GAIA_BT_BACKEND"] = "sim"
```
