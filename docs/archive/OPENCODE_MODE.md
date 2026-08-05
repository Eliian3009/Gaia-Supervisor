# OpenCode — Mode d'emploi (Gaia-Opal)

## Rôle (décision 2026-08-02)
- **OpenCode = exécuteur de code/correction** (modèles locaux GPU par défaut).
- **Hermes = superviseur permanent** : présente le diff P0→P1 avant apply, jamais d'apply aveugle.

## Modèles configurés (`C:\Users\sangoku\.config\opencode\opencode.json`)
| Rôle | Modèle | Où |
|---|---|---|
| `model` (code) | `ollama/qwen2.5-coder:7b` | GPU local (RTX 4070 Ti) |
| `small_model` (tâches) | `ollama/qwen2.5:14b-instruct-q4_K_M` | GPU local |
| `reviewer` (raisonnement, qualité) | `ollama/qwen3.6:latest` | GPU local |
| backup cloud free | `openrouter/nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` | cloud |
| option cloud payant | `deepseek/deepseek-v3.2` | cloud |

Lancement : `D:\Gaia\start_opencode.bat` (lit `openrouter_key` depuis `D:\Gaia\config\gaia.json`,
expose `OPENROUTER_API_KEY` en env, jamais en clair dans la config).

## Limitations connues (OpenCode 1.18.11, août 2026)
- **Mode `run` défaillant pour l'édition autonome** : affiche un plan JSON au lieu d'exécuter
  les outils d'édition de fichiers en non-interactif. → On utilise OpenCode en **mode consultatif**
  (revue via ses modèles), et Hermes code/valide/tranche.
- **Serveur ACP (`:4096`)** : `/ws` répond 200 mais le handshake WebSocket échoue (protocole
  ACP non documenté pour accès direct). → Exécuteur autonome ACP **non câblé** (bloquant,
  à ré-ingénierer ou attendre une version OpenCode qui expose une API REST claire).

## Workflow validé (3 boucles)
1. Hermes lance les tests réels (verify_opal.py + subprocess venv isolé).
2. Les modèles OpenCode (qwen3.6 raisonnement local) analysent les outputs et proposent des améliorations.
3. Hermes tranche, code, et présente le diff groupé P0 (stabilité) → P1 (norme) pour validation.
