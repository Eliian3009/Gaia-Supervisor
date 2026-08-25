# Ga-ia UI — 5 types d'interfaces agentiques (inspiration)

5 présentations PDF, une par type d'UI, pour inspirer la refonte de Ga-ia.
Palette **ambre/glass conservée** (couleurs de Ga-ia non modifiées).
Généré via `gen_pdf_fpdf.py` (fpdf2 + DejaVuSans Unicode).

## Les 5 types

| # | PDF | Type | Exemples réels (GitHub/HF) |
|---|-----|------|----------------------------|
| 1 | `01-01.pdf` | **Monitor** — poste de commandement (surveiller) | pyrate-llama/hermes-ui ★197, MattMagg/clawdash ★13, kyyasdev/llm-usage-monitoring |
| 2 | `02-02.pdf` | **Converse** — cœur chat agentique (dialoguer) | ianphil/chamber ★11, axelulu/agentx ★12, HF chat-ui-with-agent-examples |
| 3 | `03-03.pdf` | **Operate** — console de pilotage (piloter) | patrickdappollonio/dux ★66, dotdevdotdev/agentwire-dev ★20, Dicklesworthstone/ntm ★428 |
| 4 | `04-04.pdf` | **Compose** — atelier visuel (construire) | simstudioai/sim ★29.4k, 0xDaniiel/flowforge-ai ★33, hubertlim/SkillForge ★5 |
| 5 | `05-05.pdf` | **Command** — palette clavier (naviguer vite) | PerhapxinLab/dotdotduck ★11, IKatsuba/roost ★3, Dicklesworthstone/ntm ★428 |

## Recommandation d'architecture pour Ga-ia

Hiérarchie cible (inspirée des 5 types, garde l'ergonomie Ga-ia) :

```
HEADER  (brand + mode-switch Chat/Monitor/Operate/Compose + theme + fold + Ctrl+K)
  └─ NAV TWO-TIER  (ligne 1 fixe : Ga-ia/Agents/Outils/Paramètres
                     ligne 2 contextuelle : modules de l'agent sélectionné)
        └─ BODY
             ├─ STAGE  (centre : chat OU dashboard OU console OU canvas selon le mode)
             └─ INSIGHT RAIL  (droite, repliable : état agents, coûts, tags)
```

- **Chat (Converse)** = pilier actuel (CenterStage) → garder, intégrer les appels d'outils visibles.
- **Monitor** = transforme `status_column`/`live_creations` (aujourd'hui fantômes cachés) en une vraie carte santé dans l'Insight Rail.
- **Operate** = mode expert pour piloter les 24 modules/agents en parallèle.
- **Compose** = mode Builder (canvas) — à envisager **après** la v1 de nettoyage.
- **Command** = palette **Ctrl+K** pour sauter entre les 24 modules sans cliquer dans une nav éclatée (résout le problème d'`expert_shell.py`).

## Prototype navigable

`gaia_prototype.html` — mockup cliquable (header → nav → stage → insight repliable)
avec toggle des 5 modes. À ouvrir dans un navigateur pour valider avant implémentation
réelle dans PyQt6.

## Nettoyage déjà fait (Phase C)

- `ui/expert_shell.py` : retiré du layout les widgets morts (`AgentRail`, `ModuleChipBar`,
  `status_column`, `live_creations`) — gardés en attributs pour compat `gaia_opal`.
- Supprimés 4 fichiers orphelins : `inspector_column.py`, `knowledge_drawer.py`,
  `gaia_installer.py`, `opal_v3_qss.py` (0 référence réelle).
- `skills/dsh-bridge` sorti du gitignore (`.gitignore` édité).

## Pipeline de génération

```bash
# requiert fpdf2 + DejaVuSans.ttf (matplotlib)
python gen_pdf_fpdf.py        # -> 5 PDF
python render_previews.py     # -> 5 PNG (aperçu)
```
