# Bench — `torch.compile` sur le pipe image

Mesures réelles réalisées le **2026-08-07** sur le poste « puissance ».
Reproductible : `python scripts/bench_image_compile.py --steps 1|20`.

## Banc d'essai

| Élément | Valeur |
|---------|--------|
| GPU | NVIDIA RTX 4070 Ti (12 Gio) |
| torch | 2.5.1+cu121 · diffusers 0.39.0 · Python 3.11 (`D:\Gaia\.venv`) |
| Modèle | `stabilityai/sd-turbo` (snapshot HF local, 100 % offline) |
| Charge | 512×512, guidance 0.0, médiane sur 5-6 runs après 3 warmups |
| Chemin de code | réel : `gaia_dreams_image._get_pipe` → `image_perf.apply_perf` |

## Résultats

### 1 step (SD-Turbo nominal)

| Configuration | Médiane | Gain vs historique |
|---------------|---------|--------------------|
| `eager + slicing` (comportement historique) | 0,154 s | référence |
| **`auto` (nouveau défaut)** | **0,136 s** | **+11,6 %** |
| `compile=cudagraphs` (slicing off) | 0,142 s | +7,4 % |
| `eager` sans slicing | 0,135 s | +12,4 % |

### 20 steps (charge dominée par l'UNet)

| Configuration | Médiane | Gain vs historique |
|---------------|---------|--------------------|
| `eager + slicing` (comportement historique) | 0,977 s | référence |
| **`auto` (nouveau défaut)** | **0,696 s** | **+28,8 %** |
| `compile=cudagraphs` (slicing off) | 0,808 s | +17,3 % |
| `eager` sans slicing | 0,662 s | +32,2 % |

## Conclusion — honnête et contre-intuitive

**Sur ce poste, `torch.compile` n'apporte AUCUN gain.** À slicing égal, le backend
`cudagraphs` est une **régression** : 0,142 s vs 0,135 s (−5 %) à 1 step, et
0,808 s vs 0,662 s (**−22 %**) à 20 steps. Les frais de capture/replay des graphes
CUDA dépassent le gain sur des UNet déjà lancés en fp16.

Raison de fond : le backend `inductor` (le seul qui accélère réellement un UNet)
exige **Triton**, absent des roues Windows de torch 2.5.1 :

```
sonde inductor     -> (False, "RuntimeError: Cannot find a working triton installation")
sonde cudagraphs   -> (True,  'sonde OK')
sonde max-autotune -> (False, "RuntimeError: Cannot find a working triton installation")
```

Le gain réellement mesuré (**+11,6 % / +28,8 %**) provient donc du **second levier**
introduit avec la mesure : l'attention slicing, activé inconditionnellement jusqu'ici,
coûte ~13-32 % de vitesse et ne sert à rien sur une carte de 12 Gio en 512×512.

## Décision d'implémentation

`modules/image_perf.py` **sonde** les backends au lieu de les supposer :

- `image_compile=auto` (défaut) → n'active `torch.compile` **que** si `inductor`
  passe la sonde. `cudagraphs` est volontairement **exclu de `auto`** (mesuré plus lent).
  Sur ce poste : pas de compile, mode eager conservé.
- `image_slicing=auto` (défaut) → slicing **off** si VRAM ≥ 8 Gio, **on** sinon.
- Tout échec retombe en eager sans exception (`Trust=0`, offline-safe).

Le code est donc **prêt** pour les nœuds où `inductor` fonctionne (VM Nobara Linux,
ou Windows après installation de `triton-windows` + torch ≥ 2.7) : la sonde
l'activera automatiquement, sans modification de code.

## Réglages

| Clé (`gaia.json`) | Env | Valeurs | Défaut |
|-------------------|-----|---------|--------|
| `image_compile` | `GAIA_IMAGE_COMPILE` | `auto` \| `off` \| `inductor` \| `cudagraphs` \| `max-autotune` | `auto` |
| `image_slicing` | `GAIA_IMAGE_SLICING` | `auto` \| `on` \| `off` | `auto` |

Diagnostic rapide des backends disponibles sur un nœud :

```bash
python modules/image_perf.py
```

## À refaire sur les autres nœuds

Le verdict ci-dessus vaut **pour ce poste**. Sur la VM Nobara (Linux, Triton
disponible), relancer `python scripts/bench_image_compile.py --steps 20` et
comparer la ligne `auto` : `inductor` devrait alors s'activer et apporter un gain
supplémentaire sur l'UNet.
