# LocalAI — backend d'inférence optionnel (v2.0 / jalon L4)

*Planifié — **désactivé par défaut**. Gaia reste l'orchestrateur ; LocalAI sert les modèles.*

Upstream : [mudler/LocalAI](https://github.com/mudler/LocalAI) (MIT, API OpenAI-compatible)

LocalAI unifie plusieurs moteurs d'inférence (llama.cpp, vLLM, transformers, whisper, etc.) derrière **un** endpoint local. Il **complète** Ollama (pas un remplacement du chat par défaut) quand des besoins multi-modaux ou multi-backend apparaissent.

---

## Positionnement dans Gaia

| Composant | Rôle | Ne remplace pas |
|-----------|------|-----------------|
| **Gaia-Opal** | UI, Trust=0, agent, 21 apps | — |
| **Ollama** | LLM quotidien, mesh RJ45 | LocalAI pour le chat par défaut |
| **LocalAI** | Backend multi-modal sur Puissance | `agent_loop`, ToolRegistry, apps natives |
| **LiteLLM** | Routage vers Ollama **ou** LocalAI | `gaia_common.ollama_chat()` (fallback direct) |

```
Mini-PC / Opal UI
       │
       ├─ ollama_base → 10.0.0.1:11434   (chat, agent, embeddings — défaut)
       │
       └─ litellm_router
              ├─ route "default"    → Ollama
              └─ route "multimodal" → LocalAI 10.0.0.1:8081/v1
```

---

## Prérequis (BLOCAGE L4)

- [ ] Tag **`v1.1.1-opal`** poussé (release Gate A + B validées, `TEST_LOG.md` complété)
- [ ] Cluster **v1.2 stable** (NodeRegistry : PC Puissance 10.0.0.1 + Mini-PC 10.0.0.2, RJ45 direct)
- [ ] Disque libre ≥ 40 Go (modèles) + 4 Go pour le binaire LocalAI

Tant que ces prérequis ne sont pas verts, **ne pas installer LocalAI** sur Puissance.

---

## Quand activer LocalAI

| Cas d'usage | Module Gaia concerné | Via LocalAI |
|-------------|----------------------|-------------|
| Génération image batch | `image_gen`, Rêves | Stable Diffusion API |
| Transcription lourde | Voix (STT) | Whisper |
| TTS alternatif | `voice_engine` | `/v1/audio/speech` |
| Throughput GPU élevé | Chat (optionnel) | vLLM backend |
| GGUF HF non dispo sur Ollama Hub | Chat / agent | Chargement direct `.gguf` local |
| Outils tiers OpenAI | Terminal, intégrations | Drop-in `/v1/*` |

**Ne pas utiliser** les agents/MCP intégrés de LocalAI — doublon avec `agent_loop` + ToolRegistry Gaia.

---

## Installation Docker (cluster Gaia)

LocalAI tourne **uniquement sur le nœud Puissance** (`10.0.0.1`, RTX 4070 Ti). Le Mini-PC (`10.0.0.2`) et Gaia-Opal y accèdent via le réseau RJ45 — pas d'installation LocalAI sur le Mini-PC.

### Prérequis machine (Puissance)

| Composant | Détail |
|-----------|--------|
| **OS** | Windows 11 + Docker Desktop (WSL2) **ou** Linux |
| **GPU** | NVIDIA RTX 4070 Ti — drivers à jour |
| **NVIDIA Container Toolkit** | Obligatoire pour `--gpus all` |
| **Espace disque** | ≥ 40 Go pour les modèles (`D:\Gaia\models\localai` ou volume Docker) |

Vérifier le driver CUDA :

```bash
nvidia-smi
```

| Sortie `nvidia-smi` | Image Docker recommandée |
|---------------------|--------------------------|
| CUDA 12.x | `localai/localai:latest-gpu-nvidia-cuda-12` |
| CUDA 13.x | `localai/localai:latest-gpu-nvidia-cuda-13` |

> **Jetson ARM64** (AGX Orin, DGX Spark) : images `latest-nvidia-l4t-arm64` / `latest-nvidia-l4t-arm64-cuda-13` — **hors scope** du cluster Puissance + Mini-PC actuel. À utiliser seulement si vous ajoutez un nœud Jetson dédié.

### Conflit de port avec ntfy

`gaia.json` réserve déjà **`10.0.0.1:8080`** pour **ntfy** (notifications mesh). LocalAI écoute en interne sur `8080` dans le conteneur — on **mappe vers `8081`** sur l'hôte Puissance :

| Service | Hôte Puissance | Port conteneur |
|---------|----------------|----------------|
| **ntfy** | `8080` | — |
| **LocalAI** | `8081` | `8080` |
| **Ollama** | `11434` | — |

### Commandes Docker (Puissance — RTX 4070 Ti)

**CUDA 12** (recommandé par défaut) :

```bash
docker run -d --name local-ai \
  --restart unless-stopped \
  -p 8081:8080 \
  --gpus all \
  -v D:/Gaia/models/localai:/build/models \
  localai/localai:latest-gpu-nvidia-cuda-12
```

**CUDA 13** (si `nvidia-smi` indique CUDA 13+) :

```bash
docker run -d --name local-ai \
  --restart unless-stopped \
  -p 8081:8080 \
  --gpus all \
  -v D:/Gaia/models/localai:/build/models \
  localai/localai:latest-gpu-nvidia-cuda-13
```

Sous **Linux** (chemins volume) :

```bash
docker run -d --name local-ai \
  --restart unless-stopped \
  -p 8081:8080 \
  --gpus all \
  -v /opt/gaia/models/localai:/build/models \
  localai/localai:latest-gpu-nvidia-cuda-12
```

### Jetson ARM64 (optionnel — nœud dédié uniquement)

```bash
# AGX Orin et similaires (CUDA 12)
docker run -d --name local-ai \
  --restart unless-stopped \
  -p 8081:8080 \
  --gpus all \
  -v /opt/gaia/models/localai:/build/models \
  localai/localai:latest-nvidia-l4t-arm64

# DGX Spark (CUDA 13)
docker run -d --name local-ai \
  --restart unless-stopped \
  -p 8081:8080 \
  --gpus all \
  -v /opt/gaia/models/localai:/build/models \
  localai/localai:latest-nvidia-l4t-arm64-cuda-13
```

### Smoke test (L4.1)

**Sur Puissance** (localhost) :

```bash
curl http://127.0.0.1:8081/v1/models
curl http://127.0.0.1:8081/readyz
```

**Depuis le Mini-PC** (mesh RJ45) :

```bash
curl http://10.0.0.1:8081/v1/models
```

Réponse attendue : JSON avec liste de modèles (peut être vide tant qu'aucun `.gguf` n'est chargé).

### Gestion du conteneur

```bash
docker logs -f local-ai          # logs en direct
docker stop local-ai             # arrêt
docker start local-ai            # redémarrage
docker rm -f local-ai            # suppression (modèles conservés dans le volume)
```

### Charger un modèle GGUF

1. Placer le fichier dans le volume monté (`D:\Gaia\models\localai\` ou `/opt/gaia/models/localai/`).
2. Créer un fichier YAML de modèle LocalAI (voir [docs LocalAI](https://localai.io/basics/getting_started/)).
3. Recharger : `curl -X POST http://127.0.0.1:8081/models/load -d '{"model": "mon-modele"}'`

Exemple de modèle compatible 4070 Ti (≤ 8B Q4) : `huihui-4:8b` équivalent GGUF, `granite4.1-abliterated:8b`, etc.

### Ce qu'on n'active **pas** côté LocalAI

| Fonction LocalAI | Raison |
|------------------|--------|
| Agents intégrés | Doublon `agent_loop` Gaia |
| MCP serveur LocalAI | Doublon ToolRegistry + Skills |
| Exposition Internet | Offline-first · Trust=0 |

Gaia appelle LocalAI **uniquement** via l'API OpenAI `/v1/*` (route `multimodal` LiteLLM).

---

## Config cible (`gaia.json`)

```json
{
  "litellm_enabled": false,
  "localai_enabled": false,
  "localai_base": "http://10.0.0.1:8081/v1",
  "localai_model": "agents-a1-q4",
  "localai_timeout_connect": 2,
  "localai_timeout_infer": 120,
  "localai_backends": ["llama.cpp", "whisper"],
  "inference_routes": {
    "default": "ollama",
    "multimodal": "localai"
  },
  "ollama_base": "http://10.0.0.1:11434"
}
```

- `localai_enabled: false` → le code lit la clé mais ne bascule PAS encore.
- `localai_base` → endpoint LocalAI sur Puissance (**port hôte `8081`** — voir conflit ntfy § Docker).
- Modèles locaux référencés par nom de fichier `.gguf` (ex: `Agents-A1-abliterated-Q4_K.gguf`).

Flags à ajouter dans `core/gaia_common.py` lors de l'implémentation L4.

---

## Jalons L4.1 → L4.5

| Jalon | Contenu | Sortie |
|-------|---------|--------|
| **L4.1** | Install LocalAI (Docker sur Puissance, port **8081**) + smoke test `/v1/models` | Endpoint accessible depuis Mini-PC `10.0.0.2` |
| **L4.2** | Charger 1 GGUF local + backend Ollama en parallèle | 2 backends, 1 API |
| **L4.3** | `litellm_router` route `default` → Ollama ; route `multimodal` → LocalAI | Chat inchangé si `localai_enabled: false` |
| **L4.4** | UI : dropdown modèle + voyant LocalAI (vert=actif) | Choix visible sans redémarrage |
| **L4.5** | Basculer `localai_enabled: true` + valider battery 21 apps | `TEST_LOG.md` complété |

**Gate L4.5** : la batterie fonctionnelle (bench + smoke + review_loop) doit rester ≥ 20/20 avec LocalAI actif, sinon rollback `localai_enabled: false`.

---

## Risques évités

| Risque | Mitigation |
|--------|------------|
| Ollama unique point de défaillance | LocalAI peut router vers plusieurs backends (fallback) |
| GGUF HF non dispo sur Ollama Hub | LocalAI charge directement les `.gguf` locaux |
| Taille VRAM 4070 Ti (12 Go) | Backend llama.cpp avec offload CPU partiel configurable |
| Multi-modalité fragmentée | Un seul endpoint OpenAI-compatible pour LLM + embeddings + audio |
| Double orchestration | Agents LocalAI désactivés côté Gaia |
| Coupure cloud | Tout reste local, Trust=0 inchangé |

---

## Note VRAM (honnête)

| Modèle | Taille GGUF | VRAM 4070 Ti (12 Go) |
|--------|------------|----------------------|
| deepseek-r1-abliterated:8b | ~5 Go | ✅ OK |
| granite4.1-abliterated:8b | ~5 Go | ✅ OK |
| huihui-4:8b | ~5 Go | ✅ OK |
| Agents-A1 (35B) | 21,2 Go (Q4) | ⚠️ offload CPU requis (lent) |
| Laguna-S-2.1 (118B) | ~67 Go (Q4) | ❌ impossible |

LocalAI ne change pas la VRAM : les modèles > 12 Go nécessiteront offload CPU ou un noeud GPU plus gros.

---

## Liens

- Projet : https://github.com/mudler/LocalAI · Docs : https://localai.io/
- `FEUILLE-DE-ROUTE.md` §7 (cluster) · tâche **L4**
- `docs/V2-LLM-PIPELINES.md`
- `modules/litellm_router.py` (squelette)
- `modules/omniroute_local.py` (routes Ollama mesh)
