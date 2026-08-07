# RÈGLE 8B/9B — Quantification GGUF sur RTX 4070 Ti 12 Go (Volume 24)

## Énoncé de la règle

**Sur RTX 4070 Ti (12 Go de VRAM), Gaia privilégie les modèles 8B/9B en
quantification Q4_K_M. Les modèles 35B / 118B NE DOIVENT PAS être proposés :
l'offload CPU/RAM les rend lents et inutiles pour l'usage interactif.**

## Justification

| Taille | Quantif | Poids GGUF | Tient en 12 Go ? | Débit observé | Verdict |
|--------|---------|-----------|------------------|---------------|---------|
| 8B/9B  | Q4_K_M  | ~4,5–5,5 Go | oui (large marge KV-cache) | > 20 tok/s | **recommandé** |
| 8B/9B  | Q5_K_M  | ~5,5–6,5 Go | oui | ~15–25 tok/s | acceptable (qualité +) |
| 8B/9B  | Q6_K    | ~6,5–7,5 Go | oui, marge réduite | < 20 tok/s en contexte long | à éviter par défaut |
| 13B/14B| Q4_K_M  | ~8–9 Go | limite (KV-cache serré) | variable | au cas par cas |
| 35B    | Q4_K_M  | ~20 Go | **non** → offload | quelques tok/s | **interdit** |
| 118B   | Q4_K_M  | ~65 Go+ | **non** → offload massif | < 1 tok/s | **interdit** |

## Critères d'acceptation (Volume 24)

- Débit **> 20 tokens/s**
- VRAM occupée **< 11 Go** (1 Go réservé au système / affichage)
- Poids GGUF < VRAM disponible : aucun offload CPU

## Choix par défaut

- Modèle de chat : **8B en Q4_K_M** (`chat_model` dans la config Gaia, jamais
  codé en dur — cf. `gc.cfg("chat_model", gc.CHAT_MODEL_DEFAULT)`).
- Q5_K_M uniquement pour des tâches où la qualité prime et le contexte est court.
- Q6_K réservé aux essais hors-ligne, jamais en mode interactif.

## Application opérationnelle

1. Le sélecteur de modèle **filtre** les entrées > ~9B avant affichage.
2. Aucun `ollama pull` automatique (Trust = 0) : l'installation d'un modèle
   reste une action utilisateur explicite.
3. Le bench de référence est `scripts/bench/bench_quant.py` :

   ```bash
   PYTHONPATH=. GAIA_BASE=. python scripts/bench/bench_quant.py --list
   PYTHONPATH=. GAIA_BASE=. python scripts/bench/bench_quant.py --runs 2 --json bench_quant.json
   ```

   Il liste les modèles locaux (`ollama list`), détecte la quantification depuis
   le tag, mesure latence / tok-s / VRAM (`ollama ps`, `nvidia-smi`) et rend un
   verdict par rapport aux seuils ci-dessus. En l'absence d'Ollama, il retombe
   gracieusement sur cette règle et sort en code 0.

## Nettoyage du cache de modèles

Les quantifications non retenues (Q6_K, Q8_0, doublons) sont candidates à la
suppression manuelle (`ollama rm <tag>`). Trust = 0 : **jamais** de suppression
automatique par Gaia.
