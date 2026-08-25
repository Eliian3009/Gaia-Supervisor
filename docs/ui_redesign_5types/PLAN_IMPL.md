# Plan d'implémentation PyQt — Refonte UI Ga-ia

But : passer du prototype `gaia_prototype.html` (validé visuellement) à du **vrai code PyQt6**
dans `C:\Users\sangoku\Gaia-Supervisor`, en **gardant la palette ambre/glass**, en ne
corrigeant que le layout + le fonctionnement des modules morts (audit 2026-08-17).

Statut : **plan seul, aucun code modifié**. À exécuter APRÈS validation du prototype.

## 0. Prérequis (déjà faits en amont)
- `ui/expert_shell.py` : widgets morts retirés du layout (AgentRail, ModuleChipBar,
  status_column, live_creations conservés en attributs pour compat gaia_opal).
- 4 orphelins supprimés (inspector_column, knowledge_drawer, gaia_installer, opal_v3_qss).
- Palette ambre/glass préservée (aucun changement de thème).

## 0b. Validation prototype (2026-08-18, utilisateur)
- Palette ambre/glass : **OK**
- Hiérarchie header → nav two-tier → stage → insight repliable : **OK**
- **4 modes livrés d'un coup** (Chat + Monitor + Operate + **Compose inclus en v1**, pas reporté)
- **Ctrl+K (command palette) : validé**, à implémenter
- Insight Rail repliable : **OK**

## 1. Architecture cible (mapping prototype → code)

```
HEADER          ui/shell_chrome.py :: ShellHeader       (brand + mode_switch + theme + fold + Ctrl+K)
  └ NAV2         ui/nav_two_tier.py :: NavTwoTier        (ligne1 fixe + ligne2 contextuelle)
       └ BODY    ui/expert_shell.py :: GaiaExpertShell
            ├ STAGE   ui/center_stage.py :: CenterStage   (monté via mount_stage)
            └ INSIGHT ui/insight_rail.py :: InsightRail   (repliable via set_chrome_visible)
```

| Prototype (HTML)        | Code Ga-ia réel                        | Action |
|-------------------------|----------------------------------------|--------|
| `.header` + mode-switch | `ShellHeader`, signal `mode_changed`   | Ajouter 4 modes (chat/monitor/operate/compose) au `mode_switch` existant |
| `.nav-l1` / `.nav-l2`   | `NavTwoTier` (déjà présent)            | Déjà fait — garder |
| `.stage` (Converse)     | `CenterStage` (chat)                   | Déjà monté — intégrer appels d'outils visibles |
| `.stage` (Monitor)      | `monitoring_dashboard.py` / `status_column` | Brancher `status_column` (aujourd'hui fantôme) comme vraie carte sante |
| `.stage` (Operate)      | `GaiaExpertShell.rebuild` + `module_requested` | Mode expert : grille multi-agents (réutiliser logique existante) |
| `.stage` (Compose)      | (nouveau) `ui/compose_canvas.py`       | **Nouveau module** (canvas drag-drop) — phase 2, après v1 |
| `.insight` repliable    | `InsightRail` + `set_chrome_visible`   | Câbler le bouton fold → `insight_rail.setVisible` |
| `.cmd-overlay` (Ctrl+K) | (nouveau) `ui/command_palette.py`      | **Nouveau module** : QLineEdit overlay + filtrage des 24 modules |

## 2. Étapes d'exécution (ordre)

### Étape A — Mode-switch à 4 modes (HEADER)
- Fichier : `ui/shell_chrome.py` (ShellHeader), `ui/expert_shell.py` (header.mode_switch).
- Ajouter les modes `monitor` / `operate` / `compose` au `QButtonGroup` existant.
- Connecter `mode_changed` → `gaia_opal._switch_panel` / nouveau dispatcher `set_stage_mode(mode)`.
- Garder `MODE_EXPERT`/`MODE_NOVICE` (core/ui_mode.py) pour la bascule novice/expert.

### Étape B — Insight Rail repliable (BODY)
- Fichier : `ui/expert_shell.py` (`set_chrome_visible` existe déjà) + `gaia_opal.py` L279.
- Le bouton « ⊟ Insight » du header → `self.insight_rail.setVisible(not visible)`.
- `status_column`/`live_creations` : ne plus les cacher en fixedWidth(0) au démarrage ;
  les afficher dans l'Insight Rail (ou comme tiroirs) au lieu d'être fantômes.

### Étape C — Mode Monitor (STAGE)
- Fichier : `ui/monitoring_dashboard.py` (existe) + `ui/status_column.py` (existe).
- Brancher `StatusColumn` (pourri/fantôme) sur de vraies données (ping_fn déjà passé).
- Afficher dans le STAGE quand `mode == monitor`.

### Étape D — Mode Operate (STAGE)
- Fichier : `ui/expert_shell.py` (`rebuild`, `module_requested`) + `apps/registry.py`.
- Grille de panneaux (un par agent/module actif) + barre d'actions (stop/restart).
- Réutiliser `panel_index`/`panel_order` déjà présents.

### Étape E — Palette Command (Ctrl+K)  [NOUVEAU]
- Fichier : `ui/command_palette.py` (à créer) + hook clavier dans `gaia_opal.py`.
- `QLineEdit` overlay + `QCompleter` filtrant `apps/registry.panel_order()`.
- Émet `module_requested(idx)` → saute au module sans clic dans la nav éclatée.

### Étape F — Mode Compose (canvas)  [NOUVEAU, phase 2]
- Fichier : `ui/compose_canvas.py` (à créer) — nodes + liens (QGraphicsView).
- **Reporté après la v1** (nettoyage + monitor/operate/command). À valider séparément.

## 3. Fichiers à créer / modifier

| Fichier | Action | Risque |
|---------|--------|--------|
| `ui/shell_chrome.py` | modifier (mode-switch 4 modes) | faible |
| `ui/expert_shell.py` | modifier (câblage insight + monitor/operate stage) | moyen (compat gaia_opal) |
| `ui/command_palette.py` | **créer** | faible |
| `ui/monitoring_dashboard.py` | modifier (brancher StatusColumn) | faible |
| `ui/compose_canvas.py` | **créer** (phase 2) | moyen |
| `gaia_opal.py` | modifier (hook Ctrl+K, dispatcher mode) | moyen |
| `apps/registry.py` | lire seulement | nul |

## 4. Garde-fous (non-négociables)
- **Palette ambre/glass intacte** — aucun changement de `themes.py`/`amber_glass.py`/`minimal_qss.py`.
- **Aucun module supprimé** sauf les 4 orphelins déjà retirés.
- **Compat gaia_opal** : `expert_shell` reste l'alias `expert_sidebar`/`inspector`/`status_column`.
- **Tests** : `tests/test_imports.py` + `tests/test_ui_skin.py` doivent rester verts (ui_cube conservé).

## 5. Validation (après exécution)
- `python -m pytest tests/` verts.
- `python -m py_compile ui/*.py` sans erreur.
- Lancement manuel : vérifier les 4 modes + Ctrl+K + Insight repliable.

## 6. Bloquant push HF (séparé)
- Dataset v2 prêt : `~/dev/dsh-traces-v2/hf_dataset/agent_traces.{jsonl,parquet}` (5 épisodes, task renseigné).
- Push via `huggingface_hub` (token à fournir par l'utilisateur) — script prêt dans
  `~/dev/dsh-traces-v2/push_hf.py` (bloquant en attente du token HF).
