# Rapport d'audit qualité — Gaia-Opal Phase P1 (V6)

| Champ | Valeur |
|-------|--------|
| **Date** | 2026-08-08 |
| **Référence** | V6 — Audit qualité / portabilité des chemins |
| **Périmètre** | Phase P1 — portabilité des modules runtime |
| **Hors périmètre** | Installateur, legacy, superviseur, configuration utilisateur |

---

## 1. Synthèse exécutive

L'objectif de la phase P1 est d'**éliminer les chemins Windows codés en dur** (`D:\Gaia`) dans les **modules d'exécution** de Gaia-Opal, au profit de la racine unique **`GAIA_BASE`** (`core/gaia_common.py`, surcharge `GAIA_BASE` / `GAIA_BASE_WINDOWS`).

Cette démarche garantit le déploiement multi-plateforme, la cohérence des chemins dérivés (`config/`, `memory/`, `docs/`, etc.) et la conformité aux critères de sortie V6/V9 de la feuille de route V100.

Les corrections P1 ont été appliquées sur les modules du tableau §3. Les occurrences résiduelles (§4) restent **hors périmètre P1**.

---

## 2. Méthodologie

1. Inventaire : recherche de `D:\Gaia`, `BASE_GAIA` et fallbacks `r"D:\Gaia"` dans `modules/`
2. Correction : remplacement par `GAIA_BASE`, `gc.cfg("base")` ou chemins dérivés de `core/gaia_common`
3. Validation : commandes documentées en section 5

**Norme cible :** aucune référence littérale à `D:\Gaia` dans les modules runtime.

---

## 3. Modules corrigés en P1

> Table à compléter par les agents de correction.

| Module | Fichier | Statut P1 | Remarques |
|--------|---------|-----------|-----------|
| Historique de chat | `modules/chat_history.py` | ✅ Corrigé | `gc.cfg("base", GAIA_BASE)` |
| Alertes | `modules/alerts.py` | ✅ Corrigé | Journal JSONL sous `memory/` |
| Voix contextuelle | `modules/contextual_voice.py` | ✅ Corrigé | Chemins voix / cache |
| Gestionnaire d'archives | `modules/archive_manager.py` | ✅ Corrigé | Snapshots + manifest |
| Domotique | `modules/domotic.py` | ✅ Corrigé | Config `domotic.json` |
| Sécurité API | `modules/api_security.py` | ✅ Corrigé | `GAIA_ROOT` via `gc.cfg` |
| Images de rêves | `modules/gaia_dreams_image.py` | ✅ Corrigé | Fallback portable |
| Live Créations (UI) | `ui/live_creations.py` | ✅ Corrigé | `memory/` via `gc.cfg` |
| RAG documents | `modules/rag_docs.py` | ✅ Corrigé | `gc.GAIA_BASE` + extensions markitdown |
| Ingestion MarkItDown | `modules/markitdown_ingest.py` | ✅ Ajouté | Import gracieux, `@tool` |
| Contrats prompts | `modules/prompt_contract.py` | ✅ Corrigé | `PROMPTS_DIR` sans `D:/Gaia` |

**Livrable associé :** `core/gaia_common.py` — source unique de `GAIA_BASE`.

---

## 4. Chemins codés en dur — hors périmètre P1

| Zone | Emplacement | Justification |
|------|-------------|---------------|
| **Installateur** | `installer/` (ISS, PowerShell, templates) | Chemins cibles Windows à l'installation |
| **Legacy** | `legacy/` (`archived/`, `review-tools/`) | Code archivé, non chargé en production |
| **Superviseur** | `supervisor.py` | Couche HTTP historique ; refactor P2+ |
| **Config utilisateur** | `gaia.json` | Config locale ; `"base"` peut pointer vers `D:\Gaia` |

> D'autres modules runtime (`backup.py`, `cam_ext.py`, `face_engine.py`, …) peuvent encore porter des fallbacks via `gc.cfg("base", r"D:\Gaia")`. Migration en phase ultérieure si non couverte par P1.

---

## 5. Commandes de vérification

Depuis la racine du dépôt :

```bash
# Audit structurel Gaia-OS (sortie attendue : Gaialyzer: OK, exit 0)
python3 os.py audit

# Recherche de chemins Windows en dur — modules runtime uniquement
grep -rn 'r"D:\\Gaia"' modules/ || echo "OK — aucune occurrence dans modules/"

# Variante élargie
grep -rn 'D:\\\\Gaia' modules/ || echo "OK — aucune occurrence dans modules/"
```

**Critère P1 :** zéro correspondance dans `modules/` pour les littéraux ci-dessus.

---

## 6. État d'avancement

| Phase | Statut | Contenu |
|-------|--------|---------|
| **P0** | Terminé / intégration | Live Créations, perf image, doc V100 |
| **P1** | **Corrections appliquées** | Portabilité `GAIA_BASE` — modules §3 |
| **P2** | **En attente** | Qdrant, cluster M1, refactor `supervisor.py` |

### P2 — éléments planifiés

- Intégration **Qdrant** et mémoire agent (`task_canvas`) ;
- Jalon **cluster M1** (partage réseau Mini-PC) ;
- Migration des fallbacks résiduels hors liste P1.

---

## 7. Références

- [`FEUILLE-DE-ROUTE-GAIA-OPAL-V100.md`](FEUILLE-DE-ROUTE-GAIA-OPAL-V100.md)
- [`PLAN-MERGE-V100.md`](PLAN-MERGE-V100.md)
- [`core/gaia_common.py`](core/gaia_common.py)
- [`kernel/audit.py`](kernel/audit.py)

---

*Audit V6 — Phase P1 portabilité. Dernière mise à jour : 2026-08-08.*
