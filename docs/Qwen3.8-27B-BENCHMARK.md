# Benchmark Qwen3.8-27B — Gaia-Opal V2

**Date :** 2026-09-06  
**GPU :** RTX 4070Ti 12GB VRAM  
**Modèle :** Qwen3.8-27B-Uncensored-GGUF:Q4_K_M (17 GB)

---

## Résultats

| Modèle | Quant | Contexte | Temps (1+1=?) | Amélioration |
|--------|-------|----------|---------------|--------------|
| Original | Q4_K_M | 262144 | ~30s | — |
| **Gaia Optimized** | Q4_K_M | **16384** | **~24s** | **+20%** |

---

## Paramètres optimisés

```gpu
num_ctx: 16384      # Réduit de 262144 → moins de mémoire
num_batch: 256     # Batch plus petit
num_gpu: 35        # Couches GPU (max pour 4070Ti)
num_thread: 8      # Threads CPU
temperature: 0.7   # Cohérent
top_p: 0.9         # Créativité modérée
top_k: 40          # Vocabulaire ciblé
repeat_penalty: 1.1
num_keep: 512      # Conservation du préfixe
```

---

## Commandes

```bash
# Créer le modèle optimisé
ollama create qwen3.8-27b-gaia -f config/Qwen3.8-27B-Gaia-Optimized

# Tester
ollama run qwen3.8-27b-gaia "Ta question"
```

---

## Conclusion

L'optimisation est modeste (~20%) mais réelle. La limitation principale est la VRAM (12GB) — pour de meilleures performances, il faudrait un modèle plus léger (Qwen3:8B ou Qwen3.5-9B).
