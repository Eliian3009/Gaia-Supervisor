# État du projet — Gaia-Supervisor / Gaia-Opal

Source de vérité **version** : fichier `VERSION` à la racine (`1.0_Final`).  
Le README marketing mentionne aussi `v11.0.0` (34 apps, thème cuivre) — ce n’est **pas** la valeur de `VERSION` / `pyproject.toml`.

## Produit

Compagnon IA local **offline-first** (PyQt6 + Ollama), Trust=0.  
Audience : usage familial / bureau Windows (cible principale), développement Linux possible.

## Points d’entrée (code)

| Fichier | Rôle |
|---------|------|
| `gaia_opal_run.py` | Lanceur recommandé (crash_guard, venv, logs) |
| `os.py native` | Boot kernel + UI |
| `gaia_opal.py` | Fenêtre `GaiaOpalWindow` (PyQt6, registre `apps/`) |
| `supervisor.py` | API web legacy — **uniquement** si `GAIA_ALLOW_WEB=1` |

## Inventaire code (lu, pas « features validées »)

- **34 apps** dans `apps/registry.py` (`APP_COUNT`)
- Kernel `kernel/` + outils `ToolRegistry`
- Rust : workspace `rust/` + binaire `rust_core/` (`gaia-rust-core`)

## Docs absentes vs liées (avant cet audit)

Fichiers racine manquants alors que liés : `CONTRIBUTING.md` (rétabli), `LANCER.md`, `README.en.md`, `CHANGELOG.md`.  
`docs/TESTS.md` pointait vers `_archive/tests/` (inexistant) — corrigé vers `tests/`.

## Comment relancer la vérif

Voir `CONTRIBUTING.md` et `docs/TESTS.md`. Les résultats chiffrés de la dernière exécution sont dans `TEST_LOG.md`.
