---
name: gaia-reorg
description: Réorganiser Gaia-Opal avec workflow agent O-R-A-V — manifest 21 apps, audit, legacy M2, doc archive. Utiliser avant gros refactors structurels.
license: local-offline
compatibility: Gaia-OS
metadata:
  author: gaia
  tools: gaia_apps_manifest_status gaia_reorg_audit skills_registry_status
---

# Gaia reorg — réorganisation assistée par agents

## Quand utiliser

- Avant refactor dossiers / suppression legacy
- Après ajout apps, Spaces HF, ou couches agent (L5–L7)
- Quand registry, REGISTRE.md et hf_spaces_filters divergent

## Workflow O-R-A-V

### 1. Observer

```bash
python scripts/agent_reorg_audit.py
python scripts/review_loop.py --extended
```

Lire : `AGENT-REORG-latest.md`, `REVIEW-BOUCLE-latest.md`

### 2. Raisonner

| Finding | Priorité | Lot |
|---------|----------|-----|
| `missing_in_stack` / `missing_in_registry` | 🔴 P0 | Corriger registry ou hf_spaces_filters |
| Ponts agent_loop désync | 🟠 P1 | `core/gaia_apps_manifest.py` + agent_loop |
| Legacy stubs présents | 🟡 P2 | M2 après P0 terrain |
| Docs racine historiques | 🟢 P3 | `docs/archive/` |

### 3. Agir

- **Un lot à la fois** — pas de big-bang
- Régénérer manifest : `python scripts/agent_reorg_audit.py --build-only`
- Doc agent : maintenir `docs/AGENT-STACK.md`
- Legacy M2 : supprimer `gaia_app.py`, `gaia_opal_panels.py`, `ui/main_window.py` seulement après checklist Windows

### 4. Vérifier

```bash
python scripts/agent_reorg_audit.py
python scripts/benchmark_loop.py --quick
```

Windows : `Lancer-Review-SIM.bat` · `Lancer-Tests-GUI.bat`

## Fichiers pivots

| Fichier | Rôle |
|---------|------|
| `config/gaia_apps_manifest.json` | 21 apps × agents × intégrations |
| `apps/registry.py` | Registre UI PyQt6 |
| `config/hf_spaces_filters.json` | Stack local + Spaces |
| `core/integrations_registry.py` | 10 intégrations |
| `modules/agent_loop.py` | Ponts + O-R-A-V |

## Ne pas faire

- Remplacer ToolRegistry par outils cloud HF par défaut
- Activer `computer-use-mcp` (conflit PyQt6)
- Supprimer `supervisor.py` sans archiver dans `legacy/`
- Déplacer `modules/` en sous-dossiers sans maj `bootstrap.py` / PyInstaller

## Réflexe Ga-ia

Proposer le lot minimal, exécuter audit avant/après, confirmer avec l'humain avant suppression legacy.
