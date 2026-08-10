# Release — Gaia-Opal v1.2.0-opal

**Statut :** ✅ **TAGUÉ** — validation automatisée SIM/CI PASS · sections terrain manuelles Windows en attente  
**Date :** 2026-08-10  
**Commit :** `main` @ tag `v1.2.0-opal`  
**Branche :** `main`

---

## Résumé

| Domaine | Livrable |
|---------|----------|
| **UI mode simple v2** | Chat plein écran · combo 7 agents · tiroirs 🧠 savoir / 📷 média |
| **UI mode expert** | 24 modules · `InspectorColumn` (État + Créations) · 2 colonnes |
| **Apps** | 24 panneaux alignés (`knowledge`, `imagegen`, `unreal`) |
| **Documentation** | Guide novice MD/HTML · agents · savoir · PDF ergonomie 24 modules |
| **Qualité** | phase_correction 0 échec · bench_features 26/26 · pytest 165+10 GUI |

---

## Gates de validation

### Gate A — Automatisée (SIM/CI) ✅

| Critère | Résultat | Date |
|---------|----------|------|
| `phase_correction_runner --all` | **0 échec** (6 phases) | 2026-08-10 |
| `bench_features` | **26/26 PASS**, 0 SKIP | 2026-08-10 |
| `review_loop` | **20/20** syntaxe · 0 🔴🟠🟡 | 2026-08-10 |
| `pytest tests/ --ignore=tests/gui` | **165 passed**, 1 skipped | 2026-08-10 |
| `pytest tests/gui/ + test_apps_smoke` | **10 passed**, 1 skipped | 2026-08-10 |
| `capture_minimal_ui.py` | 5 PNG OK | 2026-08-10 |
| PDF ergonomie | 24 modules · ~17 pages | 2026-08-10 |

```bash
# Reproduire la gate A (Linux SIM)
export GAIA_BASE=$PWD GAIA_NET_BACKEND=sim QT_QPA_PLATFORM=offscreen
python3 scripts/phase_correction_runner.py --all
python3 scripts/bench_features.py
python3 -m pytest tests/ --ignore=tests/gui -q
python3 -m pytest tests/gui/ tests/test_apps_smoke.py -q
```

### Gate B — Terrain Windows (manuel) ⏳

À exécuter sur **PC Puissance** — voir [`CHECKLIST-V1.2.0-WINDOWS.md`](CHECKLIST-V1.2.0-WINDOWS.md)

| Section | Contenu | Statut |
|---------|---------|--------|
| 2 | Lancement UI (mode simple v2 + expert 24 modules) | ☐ |
| 4 | Réseau matériel réel | ☐ |
| 5 | Cluster Mini-PC RJ45 | ☐ |
| 6 | Courriel Graph M365 réel | ☐ |

---

## Tag Git

```bash
git tag -a v1.2.0-opal -m "Gaia-Opal v1.2.0 — UI v2, 24 apps, PDF ergonomie"
git push origin v1.2.0-opal
```

---

## Build optionnel (Windows)

```bat
pyinstaller build_opal.spec --noconfirm --clean
iscc installer\gaia_opal.iss
```

Artifacts : `Gaia-Opal-1.2.0-opal.exe` · `Gaia-Opal-Setup-1.2.0-opal.exe`

---

## Notes de version

- **v1.2.0-opal** : UI Gaia Minimal v2 · 24 apps · 7 agents · centre savoir · inspecteur expert fusionné · doc complète
- **v1.1.1-opal** : courriel Graph complet (code)
- **v1.0.1-opal** : i18n + checklist de base

---

## Rollback

Si gate B échoue en production : le tag reste valide pour le code SIM-validé ; publier un patch `v1.2.1-opal` sur `main` sans retirer le tag.
