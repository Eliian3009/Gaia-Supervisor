---
name: loop_engineering
description: Pilotage de boucles agentiques : RTOC, pre-vol 4 questions, anatomie 5 blocs, detection de stagnation, verifier sub-agent isole
category: developpement
---

# Loop Engineering

Pilotage de boucles agentiques : RTOC, pre-vol 4 questions, anatomie 5 blocs, detection de stagnation, verifier sub-agent isole

## Loop Engineering
1. **Pre-vol** : valider les 4 questions (tache recurrente ? condition arret scriptable ? cout de reprise supportable ? autonome ?)
2. **Etat** : fichier J:\loop.md avec header (max_iterations, condition_arret, stagnation_max) + historique append-only
3. **Cycle** : RED (max_iterations) → condition_arret (bash) → action → GREEN (assertion bash) → stagnation check → append
4. **Verifier** : modele distinct si condition arret non scriptable — jamais le meme que l'acteur
5. **Anti-patterns** : pas de self-improvement loop non isolee, pas de condition textuelle, pas d'historique complet relu
