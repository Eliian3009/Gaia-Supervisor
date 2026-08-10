# Reprise à zéro — Gaia-Opal v1.2.0-opal

> **Date :** 2026-08-10 · **Baseline :** `main` @ `25c16f0` · **Branche :** `cursor/reprise-zero-56e3`

Ce document fixe le point de départ officiel après reset. Les branches `cursor/docs-interface-minimal-56e3` et `cursor/ui-refonte-disposition-56e3` restent en archive — le travail repart **uniquement** depuis `main` propre.

---

## État validé (baseline)

| Élément | Valeur |
|---------|--------|
| Version | `v1.2.0-opal` |
| Apps | **24** (`apps/registry.py` · `APP_COUNT=24`) |
| Agents spécialisés | **7** (`core/specialist_agents.py`) |
| Mode simple | `GaiaMinimalShell` via `ui_cube.py` → `CubeHome` |
| Mode expert | `ExpertSidebar` + `CenterStage` + `StatusColumn` + `LiveCreations` |
| Tests (hors GUI) | **165 passed**, 1 skipped |
| Tests GUI smoke | **7 passed** (run séparé) |

---

## Interface mode simple (référence)

```
┌─────────────────────────────────────────────────────────────────────┐
│  Ga-ia  v1.2.0   [✨][🧠][🎨][⚙][👁][📅][🚀]   🧠  Auto ☐  Expert  │
│  Agent : Ga-ia (auto)                                                 │
├─────────────────────────────────────────────────────────────────────┤
│  [bulles chat — Vous / Ga-ia / Action / Savoir / Erreur]            │
├─────────────────────────────────────────────────────────────────────┤
│  [suggestions cliquables]                                            │
│  [champ de saisie + →]                                               │
│  [MediaBar — caméra · micro]                                         │
└─────────────────────────────────────────────────────────────────────┘
```

- **Chips agents** en en-tête (pas de combo déroulant)
- **Centre d'intelligence** 🧠 : panneau latéral coulissant (splitter)
- **MediaBar** visible en bas (pas de tiroir masqué)

---

## Documentation de référence (cette branche)

| Fichier | Rôle |
|---------|------|
| [`tuto/GUIDE-NOVICE-MINIMAL.md`](tuto/GUIDE-NOVICE-MINIMAL.md) | Tutoriel novice — interface actuelle |
| [`tuto/guide-novice-minimal.html`](tuto/guide-novice-minimal.html) | Même contenu en HTML autonome |
| [`APPS.md`](APPS.md) | Catalogue **24 apps** |
| [`AGENTS-SPECIALISES.md`](AGENTS-SPECIALISES.md) | 7 agents spécialisés |
| [`KNOWLEDGE.md`](KNOWLEDGE.md) | Centre d'intelligence |
| [`validation/screenshots/minimal-ui/`](validation/screenshots/minimal-ui/index.html) | Galerie captures minimal-ui |

---

## Hors périmètre (pour l'instant)

- Disposition UI v2 (combo agent, tiroirs média, inspecteur fusionné) — branche `cursor/ui-refonte-disposition-56e3`, **non mergée**
- Ancienne `NoviceHome` — code legacy, plus l'écran d'accueil
- Tag Git `v1.2.0-opal` — en attente validation terrain P0

---

## Prochaines étapes possibles

1. ~~**Valider** le guide novice + captures~~ ✅ fait (PR #19)
2. ~~**Aligner** docs agents + savoir + README~~ ✅ fait (cette itération)
3. **Décider** si la refonte disposition v2 doit être reprise ou réécrite from scratch
4. **Aligner** les PDF présentations (21 → 24 modules)
5. **Clôturer** les branches `cursor/*` obsolètes après merge de cette base doc

---

## Commandes de vérification

```bash
# Tests unitaires (hors GUI)
QT_QPA_PLATFORM=offscreen GAIA_NET_BACKEND=sim python3 -m pytest tests/ --ignore=tests/gui -q

# Tests GUI smoke (séparément — évite segfault PyQt6)
QT_QPA_PLATFORM=offscreen GAIA_NET_BACKEND=sim python3 -m pytest tests/gui/ -q

# Captures interface minimaliste
QT_QPA_PLATFORM=offscreen python3 scripts/capture_minimal_ui.py
```
