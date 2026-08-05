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
              └─ route "multimodal" → LocalAI 10.0.0.1:8080/v1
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

## Config cible (`gaia.json`)

```json
{
  "litellm_enabled": false,
  "localai_enabled": false,
  "localai_base": "http://10.0.0.1:8080/v1",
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
- `localai_base` → endpoint LocalAI (port 8080 par défaut).
- Modèles locaux référencés par nom de fichier `.gguf` (ex: `Agents-A1-abliterated-Q4_K.gguf`).

Flags à ajouter dans `core/gaia_common.py` lors de l'implémentation L4.

---

## Jalons L4.1 → L4.5

| Jalon | Contenu | Sortie |
|-------|---------|--------|
| **L4.1** | Install LocalAI (binaire ou container) sur Puissance + smoke test `/v1/models` | Endpoint local qui répond depuis Mini-PC |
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
