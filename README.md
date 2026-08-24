# Gaia-OS — Mesh Agentique Local

> Orchestrateur 100% local sur mesh 2 PCs (RJ45 direct, 1ms). Bus NATS + modules
> découplés. Inspiré des principes du *BLUEPRINT llama.cpp/Qwen3* (Michel Husson) :
> arrêt sur assertion bash vérifiable, file-system-first, chaînes de repli par rôle.

## Topologie

```
┌─────────────────────┐              RJ45 1ms              ┌─────────────────────┐
│   PC PUISSANCE      │◄─────────────────────────────────►│   MINI-PC (relais)   │
│   10.0.0.1          │                                   │   10.0.0.2          │
│   RTX 4070 Ti 12GB  │                                   │   Ryzen 9 (CPU)     │
│                     │                                   │                     │
│  Ollama :           │                                   │  Ollama :           │
│  ├ qwen3:14b        │                                   │  ├ Qwen3-VL-4B  👁️  │
│  ├ Qwen2.5-VL-7B 👁️ │                                   │  ├ Qwen3-ASR   🎤    │
│  └ qwen2.5-coder:7b │                                   │  ├ Qwen3-TTS   🔊    │
└─────────┬───────────┘                                   │  └ Qwen3-Embed 🧮    │
          │ NATS (localhost:4222)                         └─────────┬───────────┘
          ▼                                                      ▲
   ┌──────────────────────────────────────────────────────────┐  │
   │  gaia_bus : sujets gaia.<module>.<action>                 │──┘
   │  (route, vision, voice, code, llm, verify, rag)           │
   └──────────────────────────────────────────────────────────┘
```

## Arborescence (worktree `feat/gaia-bus`)

```
Gaia-Supervisor-bus/
├── bus/                    # Socle bus NATS
│   ├── README.md           #   archi, sujets, topologie mesh
│   ├── client.py           #   classe GaiaBus (publish/subscribe/request)
│   └── test_mesh.py        #   test loopback round-trip
├── vision/                 # Module vision agentique (GPU 4070Ti)
│   ├── agent.py            #   gaia.vision.request : describe / tools(JSON)
│   └── test_loopback.py
├── voice/                  # Squelettes voix
│   ├── asr_service.py      #   gaia.voice.asr  (faster-whisper local)
│   └── tts_service.py      #   gaia.voice.tts  (Piper)
├── embeddings/
│   └── upgrade.py          # ré-index RAG via Qwen3-Embedding → table notes_qwen
├── router/
│   └── route.py            # gaia.route : routage par règles FR (0 LLM)
├── verifier/               # [NOUVEAU] Validation isolée (Blueprint §4-5)
│   ├── verify.py           #   gaia.verify.request : lit fichiers + assertion bash
│   ├── test_verify.py      #   test réel → PASS ✅
│   └── journal.jsonl       #   trace RED/GREEN (File over App)
└── AGENTS.md
```

Runtime local (hors git) dans `C:\Users\sangoku\gaia-stack\` :
`bin/nats-server.exe`, `bus-venv/`, `venv/`, `rag/`, `voice/`, `relay/`.

## Modèles par nœud

| PC Puissance (10.0.0.1) | Mini-PC relais (10.0.0.2) |
|---|---|
| qwen3:14b (LLM principal) | Qwen3-VL-4B (vision agentique) |
| Qwen2.5-VL-7B (vision GPU) | Qwen3-ASR-0.6B (speech-to-text) |
| qwen2.5-coder:7b (code) | Qwen3-TTS-1.7B (text-to-speech) |
| | Qwen3-Embedding-0.6B (embeddings RAG) |
| | qwen3:4b, qwen3.5:4b (chat CPU) |
| | gemma3:4b, gemma4:12b, nomic-embed-text |

## Démarrer le bus

```bash
# 1. Lancer NATS (binaire local)
C:/Users/sangoku/gaia-stack/bin/nats-server.exe -p 4222 -a 127.0.0.1

# 2. Lancer un module (ex: verifier)
C:/Users/sangoku/gaia-stack/bus-venv/Scripts/python.exe verifier/verify.py

# 3. Tester la boucle fermée
C:/Users/sangoku/gaia-stack/bus-venv/Scripts/python.exe verifier/test_verify.py
```

## Modules disponibles

| Sujet NATS | Module | Statut |
|---|---|---|
| `gaia.route` | router/route.py | ✅ règles FR (vision > voice > coder > llm) |
| `gaia.vision.request` | vision/agent.py | ✅ describe + tools(JSON) testés RÉELLEMENT |
| `gaia.voice.asr` / `gaia.voice.tts` | voice/* | 🟡 squelettes (faster-whisper/Piper) |
| `gaia.rag.search` | embeddings/upgrade.py | 🟡 index Qwen3-Embedding (table notes_qwen) |
| `gaia.verify.request` | verifier/verify.py | ✅ assertion bash + journal.jsonl |

## Principe de vérification (Blueprint §1.4 n°2)

> Arrêt sur assertion bash vérifiable — jamais sur jugement qualitatif.

Chaque module qui produit une sortie de fichier peut publier sur
`gaia.verify.request` avec `files` + `assertion`. Le verifier renvoie
`[OK]` / `[ECHEC]` dans `journal.jsonl`. C'est la boucle fermée du mesh.

## Prochaines étapes

- [ ] NATS sur le mini-PC (déploiement manuel — SSH fermé, voir `relay/deploy.md`)
- [ ] Câbler vision→verifier automatiquement après chaque requête
- [ ] Routeur LLM (qwen3:1.7b) en remplacement des règles
- [ ] Gateway Telegram branchée au bus
- [ ] Health-check providers + round-robin (failover 4070Ti → Ryzen9)

## Branche

`feat/gaia-bus` (worktree isolé depuis `origin/main`, aucun code existant modifié).
PR : https://github.com/Eliian3009/Gaia-Supervisor/pull/new/feat/gaia-bus
