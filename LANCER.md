# Lanceurs Gaia-Opal — index

**v1.0_Final** · 32 apps · résolution Python via `config/gaia.json` → `.venv` (aucun `D:\Gaia` en dur)

---

## Quotidien (racine)

| Fichier | Usage |
|---------|--------|
| **`Lancer-GaiaOpal-Avec-Ollama.bat`** | **Recommandé** — démarre Ollama + Gaia-Opal |
| `Lancer-GaiaOpal-Mode-Simple.bat` | Mode novice — chat Ga-ia |
| `Lancer-GaiaOpal-Mode-Expert.bat` | Mode expert — 32 modules + 5 skins |
| `Lancer-GaiaOpal.bat` | Boot `os.py native` (raccourci bureau) |
| `Lancer-GaiaOpal-Diag.bat` | Diagnostic — log complet, fenêtre reste ouverte |

---

## Validation / tests (racine)

| Fichier | Usage |
|---------|--------|
| **`Lancer-Gate-Publication.bat`** | Gate publication (registry, skins, pytest) |
| `Lancer-Tests-GUI.bat` | Smoke tests GUI offscreen |
| `Lancer-Benchmark.bat` | Menu : modèles Ollama · boucle dev · gate |
| `Lancer-Verify-Real-PC.bat` | Vérif backends réels (Wi-Fi, pas SIM) |

---

## Développement (`scripts/launchers/dev/`)

| Script | Rôle |
|--------|------|
| `gate-publication.bat` | Gate DEBUG-FULL (61 tests) |
| `benchmark-modeles.bat` | Bench Ollama qualité + débit |
| `benchmark-loop.bat` | Review + bench_features (legacy) |
| `phase-loop.bat` | Boucle phases review+bench+tests |
| `phase-correction.bat` | 6 phases + screenshots |
| `review-sim.bat` | Relecture conventions étendue |
| `agent-reorg.bat` | Audit réorganisation apps |
| `verify-real-pc.bat` | Vérif matériel réel |
| `supervisor-legacy.bat` | API web `:8001` (obsolète) |
| `checklist-v1.0.1.bat` | ⚠️ obsolète — v1.0.1 |
| `checklist-v1.2.0.bat` | ⚠️ obsolète — v1.2.0 |

Les fichiers `Lancer-*.bat` à la racine pour ces scripts sont des **redirections** (compatibilité docs).

---

## Documentation (`scripts/launchers/docs/`)

| Script | Ouvre |
|--------|-------|
| `presentation-modules.bat` | `docs/presentation/index.html` |
| `presentation-interfaces.bat` | `docs/presentation/interfaces.html` |
| `presentations-ui-unifiee.bat` | 5 concepts UI unifiée |
| `tuto-modes.bat` | Tutoriel modes novice/expert |

---

## Obsolètes

| Fichier | Remplacement |
|---------|--------------|
| `Lancer-GaiaOpal-Log.bat` | `Lancer-GaiaOpal-Mode-Simple.bat` + `logs/` |
| `Lancer-Supervisor.bat` | `Lancer-GaiaOpal.bat` |
| `Lancer-Checklist-V1.0.1.bat` | `Lancer-Gate-Publication.bat` |
| `Lancer-Checklist-V1.2.0.bat` | `Lancer-Gate-Publication.bat` |

---

## Helper partagé

`scripts/launchers/_common.bat` — résout `GAIA_BASE`, `PYTHONPATH` et `%PY%` depuis `config/gaia.json`.
