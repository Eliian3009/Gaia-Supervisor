# Release draft — v1.1.1-opal

**Statut :** 🟡 **DRAFT** — tag après validation terrain Windows  
**Branche :** `main`  
**VERSION fichier :** `1.1.1-opal` (préparé, non tagué Git)

---

## Résumé

| Domaine | Livrable |
|---------|----------|
| **Courriel Graph** | sendMail · boîte · détail · suppression · lu/non-lu · dossiers · reply/forward · recherche · PJ · sync brouillons |
| **UI** | Onglet **Boîte** · badge non-lus colonne droite · notif ntfy |
| **Qualité** | `phase_loop` · 21 tests oauth + 3 v2 · review/benchmark green (Linux SIM) |
| **Legacy** | Stubs v1.1 + archives `legacy/archived/` |
| **v2.0** | Squelettes LiteLLM / DSPy / Qdrant (désactivés) |

---

## Gates avant tag `v1.1.1-opal`

### Gate A — v1.0.1 terrain (P0, peut précéder ou fusionner)

```bat
Lancer-Checklist-V1.0.1.bat
```

| Critère | Seuil |
|---------|-------|
| `bench_features` | **24/24** PASS (0 SKIP PyQt6) |
| `test_apps_smoke` | **3/3** PASS |
| `review_loop` | **20/20** · 0 🔴🟠🟡 |
| Réseau réel | Section 4 checklist OK |
| RJ45 Mini-PC | Section 5 checklist OK |

Tag optionnel intermédiaire : `v1.0.1-opal`

### Gate B — Courriel Graph v1.1.1 (P0)

Prérequis : `GAIA_OAUTH_UI=1` ou `oauth_ui_enabled: true` · `config/oauth.json` · **reconnexion OAuth** (scopes `Mail.ReadWrite`)

| # | Test manuel | OK |
|---|-------------|-----|
| B.1 | Onglet Microsoft → connecté | ☐ |
| B.2 | Boîte → 4 dossiers + actualiser | ☐ |
| B.3 | Lu / non lu sur un message | ☐ |
| B.4 | Badge `🔴 N non lu` colonne droite | ☐ |
| B.5 | Répondre ou transférer (Trust=0) | ☐ |
| B.6 | Recherche + sync brouillons Graph | ☐ |
| B.7 | Envoi brouillon via Graph | ☐ |

---

## Commandes de clôture (après gates OK)

### 1. Entrée `TEST_LOG.md`

```markdown
## YYYY-MM-DD — validation-v1.1.1-opal-windows
- Résultat : PASS
- bench_features : 24/24
- test_apps_smoke : 3/3
- graph : connect + boîte + sendMail OK
- reseau reel : OK (si applicable)
```

### 2. Tag Git

```bat
git pull origin main
git tag -a v1.1.1-opal -m "Gaia-Opal v1.1.1 — Graph courriel complet + legacy stubs"
git push origin v1.1.1-opal
```

### 3. Build optionnel

```bat
pyinstaller build_opal.spec --noconfirm --clean
iscc installer\gaia_opal.iss
```

EXE : `dist/Gaia-Opal-<version>/Gaia-Opal-<version>.exe` · MSI : `dist/installer/Gaia-Opal-Setup-<version>.exe`

---

## Scripts associés

| Script | Rôle |
|--------|------|
| `Lancer-Checklist-V1.0.1.bat` | Gate A (bench + GUI + review) |
| `Lancer-Phase-Loop.bat` | Toutes phases review+bench+tests |
| `Lancer-GaiaOpal.bat` | UI terrain |

---

## Rollback

Si gate échoue : **ne pas taguer**. Corriger sur `main`, re-run `Lancer-Phase-Loop.bat`, mettre à jour ce document.

Tag précédent stable : `v1.0.0-opal`

---

## Notes version

- **v1.0.1-opal** : i18n + checklist + validation terrain de base  
- **v1.1.1-opal** : tout v1.0.1 + courriel Microsoft Graph complet (code)  
- **v1.2** (futur) : affinements PJ binaires, brouillons Graph bidirectionnels, marqueurs avancés  
- **v2.0** : activer `litellm_enabled` / `dspy_enabled` / `qdrant_enabled`
