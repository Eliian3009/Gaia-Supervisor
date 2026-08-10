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

## Interface mode simple (référence v2)

```
┌─────────────────────────────────────────────────────────────────────┐
│  Ga-ia  v1.2.0   [Agent ▼]   📷  🧠  Auto ☐  Expert                 │
├─────────────────────────────────────────────────────────────────────┤
│  [chat plein écran — bulles Vous / Ga-ia / Action / Savoir]         │
│  [suggestions] · [champ de saisie + →]                              │
│  📷 tiroir média (masqué par défaut) · 🧠 tiroir savoir (droite)    │
└─────────────────────────────────────────────────────────────────────┘
```

- **Combo agent** en en-tête (7 agents)
- **Centre d'intelligence** 🧠 : tiroir latéral 360px
- **Média** 📷 : tiroir bas (masqué par défaut)
- **Mode expert** : inspecteur fusionné (État + Créations en onglets)

---

## Documentation de référence (cette branche)

| Fichier | Rôle |
|---------|------|
| [`tuto/GUIDE-NOVICE-MINIMAL.md`](tuto/GUIDE-NOVICE-MINIMAL.md) | Tutoriel novice — interface actuelle |
| [`tuto/guide-novice-minimal.html`](tuto/guide-novice-minimal.html) | Même contenu en HTML autonome |
| [`APPS.md`](APPS.md) | Catalogue **24 apps** |
| [`AGENTS-SPECIALISES.md`](AGENTS-SPECIALISES.md) | 7 agents spécialisés |
| [`EQUIPE-AGENTS.md`](EQUIPE-AGENTS.md) | Matrice équipe × 24 apps |
| [`KNOWLEDGE.md`](KNOWLEDGE.md) | Centre d'intelligence |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Architecture v1.2 — couches, modes, chat, kernel |

---

## Hors périmètre (pour l'instant)

- Ancienne `NoviceHome` — code legacy, plus l'écran d'accueil
- Tag Git `v1.2.0-opal` — en attente validation terrain P0

---

## Prochaines étapes possibles

1. ~~**Merger** baseline doc (PR #19)~~ ✅
2. ~~**UI v2** — combo, tiroirs, inspecteur~~ ✅ (branche `cursor/ui-v2-complete-56e3`)
3. ~~**PDF ergonomie 24 modules**~~ ✅
4. **Clôturer** les branches `cursor/*` obsolètes
5. ~~**Tag** `v1.2.0-opal`~~ ✅ (gate A SIM/CI) — gate B Windows manuelle en attente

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
