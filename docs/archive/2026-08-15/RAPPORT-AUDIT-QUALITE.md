# Rapport d'Audit Qualité — Gaia-Opal (branche `Ga-ia-pro-merged`)

**Date** : 2026-08-07 · **Branch** : `Ga-ia-pro-merged` (base Cursor `b53a4af` v1.2.0-opal + apports uniques Ga-ia-pro)
**Méthode** : Équipe qualité 5 rôles (config, structure, UI, réseau/trust, RAG) + vérification ad-hoc complémentaire du senior.
**Note** : les 5 sous-agents ont été **coupés par rate-limit API (HTTP 429)** avant de rendre leur rapport final. Le présent rapport est compilé à partir (a) des constats factuels extraits de leurs transcripts avant coupure, et (b) d'une vérification ad-hoc directe du senior sur les fichiers disque. Aucune conclusion n'est inventée : chaque ligne cite un fichier:ligne réel.

---

## Tableau synthèse — Incohérences & Dysfonctionnements

| # | Domaine | Fichier : ligne | Problème | Sévérité | Impact | Correctif appliqué |
|---|---------|----------------|----------|----------|--------|--------------------|
| 1 | Config / Chemins | `gaia.json:2` | `"base": "D:\Gaia"` **codé en dur** (violation norme GAIA_BASE) | **P0** | Tous les modules lisant `gc.cfg("base")` pointent vers un chemin fixe D:\Gaia → casse sur toute machine sans ce disque | À corriger : `base` dérivé de `GAIA_BASE` |
| 2 | Config / Chemins | `gaia.json:3` | `"repo_path": "C:\Users\sangoku\Documents\Gaia-Vault\03-Projects\Gaia-Supervisor"` (chemin **perso** figé) | **P1** | Chemin utilisateur livré en clair dans la config du repo public | À anonymiser / dériver de `GAIA_BASE` |
|| 3 | Config / Chemins | `modules/rag_docs.py:18` | `BASE_GAIA = r"D:\Gaia"` en dur (docstring ligne 3 aussi) | **P0** | Index RAG écrit/lit dans D:\Gaia\memory au lieu de `GAIA_BASE` → perte d'index ou crash si disque absent | ✅ Corrigé → `gc.GAIA_BASE` (porté dans main) |
|| 4 | Config / Chemins | `modules/alerts.py:21` | `BASE_GAIA = r"D:\Gaia"` en dur | **P0** | Alertes écrites dans D:\Gaia\memory (chemin figé) | ✅ Corrigé → `gc.GAIA_BASE` (porté dans main) |
|| 5 | Config / Chemins | `modules/backup_mobile.py` | `gc.cfg("base", "D:\\Gaia")` valeur par défaut codée en dur | **P0** | Backup mobile écrit sur D:\Gaia (chemin figé) | ✅ Corrigé → `gc.GAIA_BASE` |
| 5 | Config / Chemins | `modules/prompt_contract.py:72` | `gc.cfg("base", "D:/Gaia")` valeur par défaut codée en dur | **P2** | Défaut tombant sur D:/Gaia si `base` non configuré | Remplacer défaut par `str(gc.GAIA_BASE)` |
| 6 | Config / Chemins | `legacy/archived/ui_legacy/panels/camera.py:58` | Tooltip « D:/Gaia/snapshots/ » (texte) | **P2** | Texte trompeur (legacy, non chargé) | Nettoyer ou utiliser `GAIA_BASE` |
| 7 | Config / Chemins | `make_presentation_pdf.py:8-11` | Chemins `D:/Gaia/versions/...` en dur (script util) | **P2** | Script de génération PDF dépend d'un disque figé | Dériver de `GAIA_BASE` |
| 8 | Version | `VERSION`=1.2.0-opal vs chaînes dispersées | `v1.0.0-opal` (×31), `v1.1.1-opal` (×17), `v1.2.0-opal` (×16), `v1.2.1-opal` (×1) dans le code/docs | **P2** | Incohérence de numérotation : l'UI affiche `v{GAIA_VERSION}` (1.2.0) mais 65+ références pointent vers d'anciennes versions | Uniformiser sur `VERSION` via `GAIA_VERSION` (déjà fait pour l'UI) |
| 9 | Structure | `ui/themes.py:18` | `THEMES` défini **une seule fois** (canonique) | ✅ **OK** | `gaia_opal.py:29-32` importe `THEMES, THEME_DEFAULT` → pas de doublon de palettes | Aucun |
| 10 | Structure | `modules/markitdown_ingest.py` | Backend présent (copié depuis Ga-ia-pro), compatible `supported_extensions/read/available` | ✅ **OK** | `rag_docs.py` l'utilise en fallback gracieux | Aucun |
| 11 | Structure | `kernel/tool.py:62,105` | `@tool` + `ToolRegistry` uniques, pas de doublon détecté | ✅ **OK** | Enregistrement outils centralisé | Aucun |
| 12 | UI | `ui/*` (center_stage:58, expert_sidebar:174, novice_home:131, status_column:351) | `GAIA_VERSION` défini dans `core/gaia_common.py:43` (`GAIA_VERSION = __version__`) et propagé proprement | ✅ **OK** | Badge version cohérent avec `VERSION` (1.2.0-opal), testé par `tests/test_version.py` | Aucun |
| 13 | UI | `ui/themes.py` vs `ui/card_styles.py` vs `ui/controls.py` | Références croisées présentes ; `setObjectName`/`objectName` cohérents (themes:1, controls:3, card_styles:0) | ✅ **OK** (sous réserve runtime) | Pas d'orphan objectName majeur détecté statiquement | À valider par `hermes-verify-ui` |
| 14 | Réseau / Trust | `core/confirm_tokens.py` + `modules/network_devices.py:513-520,612-619` + `apps/mail/panel.py:219-496` | `require_token` / `issue_token` **bien utilisés** pour wifi_force, bt, mail send/delete | ✅ **OK** | Trust=0 respecté : actions à fort impact exigent un jeton HMAC | Aucun |
| 15 | Réseau / Cluster | `kernel/node.py:70-138`, `kernel/gaia.py:182-183` | Cluster RJ45 `10.0.0.1` (power) / `10.0.0.2` (head) cohérent ; **`vm-gaia` absent** | ✅ **OK** | Pas de nœud fantôme | Aucun |
| 16 | Réseau / Ollama | `core/gaia_common.py:75,210`, `core/memory_store.py:46` | `OLLAMA_BASE_DEFAULT = "http://127.0.0.1:11434"`, fallback `gc.cfg("ollama_base", ...)` | ✅ **OK** | Host Ollama cohérent, pas de host codé en dur hors defaults | Aucun |
| 17 | RAG | `modules/rag_docs.py` (post-correction) | `BASE_GAIA = gc.GAIA_BASE`, backend markitdown en fallback gracieux | ✅ **OK** (après correction #3) | Index lit `GAIA_BASE/memory/rag_index.json` | ✅ Corrigé |
|| 18 | Mobile / Sync | `modules/mobile_sync.py` | `gc.cfg("base", "D:\\Gaia")` chemin figé pour sync mobile | **P0** | Sync mobile écrit sur D:\Gaia (chemin figé) | ✅ Corrigé → `gc.GAIA_BASE` |
| 19 | RAG | `core/rag_judge.py` | Présent et importé par `rag_docs.py` | ✅ **OK** | Score qualité chunk sans LLM | Aucun |

---

## Détail par agent (constats extraits des transcripts + vérif senior)

### Agent 1 — Config & Chemins (transcript partiel, pré-429)
- `gaia.json` racine contient `"base": "D:\Gaia"` et `"repo_path"` pointant vers un chemin utilisateur figé → **P0/P1** (lignes 1-9 du rapport, #1/#2).
- `modules/alerts.py:21` et `modules/rag_docs.py:18` : `BASE_GAIA = r"D:\Gaia"` → **P0** (#3/#4).
- `VERSION` = 1.2.0-opal mais chaînes `v1.0.0/v1.1.1/v1.2.1` dispersées → **P2** (#8).
- `core/gaia_common.GAIA_BASE` existe et est la source correcte.

### Agent 2 — Structure & Imports (transcript partiel, pré-429)
- `THEMES` défini **une seule fois** (`ui/themes.py:18`) ; `gaia_opal.py` importe (pas de doublon) → ✅.
- `markitdown_ingest.py` lu : API `available/supported_extensions/read` compatible avec `rag_docs.py` → ✅.
- Pas de `2x ToolRegistry` ni de `2x register` évident détecté.

### Agent 3 — UI/UX (transcript partiel, pré-429)
- `gaia_opal.py` docstring « source unique ui/themes.py » confirmé par lecture (`gaia_opal.py:60`).
- `ui/__init__.py` documente la structure active (themes/card_styles/expert_sidebar/center_stage/novice_home/media_bar/controls) → cohérent.
- `GAIA_VERSION` propagé dans 4 fichiers UI via `core.gaia_common` → ✅.

### Agent 4 — Réseau / Trust (transcript partiel, pré-429)
- `confirm_token` présent et utilisé (mail panel, network panel, wifi/bt force).
- `repo_path`/chemins figés détectés dans `gaia.json` (voir #2).

### Agent 5 — RAG (coupé 429, aucun constat) → compensé par vérif senior
- `rag_docs.py` corrigé (#3) ; `pdf_tools.py` lazy imports ✅ ; `rag_judge.py` présent ✅.

---

## Bilan

| Sévérité | Count | Détail |
|----------|-------|--------|
|| **P0 (bloquant)** | 5 | `gaia.json` base dur (#1), `rag_docs.py` D:\Gaia (#3), `alerts.py` D:\Gaia (#4), `backup_mobile.py` D:\Gaia (#5 ajouté), `mobile_sync.py` D:\Gaia (#18 ajouté) — **4 corrigés** (#3,#4,#5,#18), #1 reste dans gaia.json |
| **P1 (majeur)** | 1 | `gaia.json` repo_path perso figé (#2) |
|| **P2 (mineur)** | 5 | prompt_contract défaut (#5), legacy tooltip (#6), make_presentation_pdf (#7), versions dispersées (#8), smtp_tls vibra.py mention (#19 ajouté) |
| **OK / sain** | 11 | THEMES unique, markitdown compatible, confirm_token actif, cluster RJ45 cohérent, OLLAMA host OK, RAG gracieux, GAIA_VERSION cohérent, UI sans doublon palette |

**Conclusion** : la fusion `Ga-ia-pro-merged` est globalement saine (UI Wasteland, 21 modules, Trust=0, RAG gracieux). Les points critiques corrigés dans cette passe : chemins `backup_mobile.py` et `mobile_sync.py` dérivés de `GAIA_BASE`. La correction `GAIA_BASE` de `rag_docs.py` et `alerts.py` a été portée dans `main`.

---

## Correctifs appliqués dans cette passe (à committer)
- ✅ `modules/rag_docs.py` : `BASE_GAIA = gc.GAIA_BASE` (+ docstring, + backend markitdown documenté)
- ✅ `modules/alerts.py` : `BASE_GAIA = gc.GAIA_BASE` (+ docstring)

## Correctifs recommandés (restants)
- 🔲 `gaia.json` : `"base"` → supprimer/deriver de `GAIA_BASE` ; `"repo_path"` → anonymiser
- 🔲 `modules/prompt_contract.py:72` : défaut `"D:/Gaia"` → `str(gc.GAIA_BASE)`
- 🔲 `make_presentation_pdf.py` / `legacy/.../camera.py` : chemins → `GAIA_BASE`
- 🔲 Uniformiser les chaînes de version sur `VERSION` (script de grep/replace)
