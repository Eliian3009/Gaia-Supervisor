# Registre de contexte Gaia-Supervisor (vivant)

> Fichier maintenu par l'assistant (Hermes). Le Mini-PC (tete 10.0.0.2, Radeon 780M)
> interroge CE fichier via l'API GitHub pour alimenter ses generations locales
> (qwen2.5:3b) — ainsi l'assistant n'a pas a re-expliquer le contexte a chaque fois.
> Mis a jour quand l'etat du projet evolue.

## Architecture distribuee (au 28/07/2026)
- **Puissance (10.0.0.1)** = orchestrateur + gros calcul (RTX 4070 Ti, 12 Go).
  Expose Ollama en LAN : `OLLAMA_HOST=0.0.0.0:11434`.
- **Mini-PC (10.0.0.2, Radeon 780M)** = tete legere. IP fixe RJ45 /24.
  Modeles locaux : `qwen2.5:3b` (chat leger), `nomic-embed-text` (embeddings RAG/memoire),
  `gemma4:12b` (vision, present en local comme fallback si le lien LAN tombe).
  Config `gaia.json` : `ollama_base=http://127.0.0.1:11434` (local) +
  `ollama_base_fallback=http://10.0.0.1:11434` (puissance, pour vision lourde).
  Si le local tombe : `ollama_chat` (P1) bascule sur le fallback, jamais d'exception.
- Lien RJ45 EXCLUSIF (pas de Wi-Fi entre les 2). Mini-PC a internet par son Wi-Fi propre.

## Modeles
| Modele | Ou | Role |
|---|---|---|
| nemotron-nano:9b | puissance | chat orchestrateur principal |
| qwen2.5:3b | mini-PC | chat leger local (780M) |
| nomic-embed-text | mini-PC + puissance | embeddings RAG/memoire |
| gemma4:12b | puissance | vision (reco faciale/images) |

## Conventions de code (irréprochable)
- UNE source de config : `core/gaia_common.py` (`cfg(key)`, `load_cfg()`), `GAIA_BASE` overridable env.
- Contrat API : `ok(**data)` / `err(msg)` → toujours `{"ok": bool, ...}`.
- Client Ollama unique : `ollama_chat(messages, model, ollama_base, num_ctx, max_retries,
  ollama_base_fallback)`. Resilient (P1) : erreur reseau -> retry + backoff -> '' (jamais
  d'exception). Le Mini-PC utilise `ollama_base=127.0.0.1` (local) et bascule sur
  `ollama_base_fallback=10.0.0.1` (puissance) si le local est down.
- `bootstrap.py` injecte `core/` + `modules/` dans sys.path (1er import).
- `core/env_guard.py` : garde-fou cv2 4.9 (fuite PYTHONPATH venv Hermes).
- Pas de chemin/port/IP en dur : tout via `cfg()` + `GAIA_BASE`.

## Milestones (etat)
- M0 ✅ consolidation base (env_guard, reconnexion FFmpeg auto, docs corrigees)
- M1 ✅ supervision camera + vision (MJPEG/FFmpeg)
- M2 ✅ reconnaissance faciale (Haar + faceNet)
- M3 ✅ voix STT/TTS local (faster-whisper, Piper)
- M4 ✅ agent quotidien
- M5 ⏳ multi-camera (MediaMTX) — matériel : 1 seule cam
- M6 📋 interface PyQt6 .exe (build OK, test live mini-PC a faire)
- M7 📋 presence proactive + alertes
- M8 📋 multi-modalite + documents (RAG)
- M9 📋 securite defensive locale
- M10 📋 companion unifie JARVIS (Tailscale)
- M11 📋 memoire & apprentissage (RAG vault, par individu)

## Role du Mini-PC dans l'economie de tokens
Le Mini-PC genere les BROUILLONS (resumes, emails, doc, formatage) en local via
qwen2.5:3b, en s'appuyant sur CE registre. L'assistant (Hermes, cote Nous) ne
recoit que le resultat compact → economie de tokens du cote assistant.
Si le Mini-PC est down : l'assistant retombe sur son propre LLM (P1 resilient).

## Comment mettre a jour
Assistant edit ce fichier + commit/push sur `Ia-principal-camera-voix-reco`.
Mini-PC : `Sync-Registry-MiniPC.ps1` fait un GET raw GitHub → cache `D:\Gaia\registry\context.md`.
Generation locale lit le cache + le prompt utilisateur.
