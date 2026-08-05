# LocalAI Backend — Serveur unifié de modèles (jalon L4)

> Source : https://github.com/mudler/LocalAI
> LocalAI = API OpenAI-compatible qui unifie plusieurs moteurs d'inférence
> (llama.cpp, vLLM, transformers, whisper, etc.) derrière UN endpoint local.
> Il **remplace/étend Ollama** (jalon 19 de la feuille de route) quand Ollama
> ne suffit plus (embeddings multiples, audio, vision, multi-backend).

---

## Prérequis (BLOCAGE L4)

- [ ] Tag **`v1.1.1-opal`** poussé (release Gate A + B validées, `TEST_LOG.md` complété)
- [ ] Cluster **v1.2 stable** (NodeRegistry : PC Puissance 10.0.0.1 + Mini-PC 10.0.0.2, RJ45 direct, `vm-gaia` SUPPRIMÉ)
- [ ] Disque libre ≥ 40 Go (modèles) + 4 Go pour le binaire LocalAI

Tant que ces 2 prérequis ne sont pas verts, **ne pas installer LocalAI** sur Puissance.

---

## Pourquoi (risques évités en l'installant trop tôt)

| Risque | Comment LocalAI les évite (quand il est prêt) |
|--------|-----------------------------------------------|
| Ollama unique point de défaillance | LocalAI peut router vers plusieurs backends (fallback) |
| GGUF HF non dispo sur Ollama Hub | LocalAI charge **directement** les `.gguf` locaux (pas de registre) |
| Taille VRAM 4070 Ti (12 Go) | Backend llama.cpp avec offload CPU partiel configurable |
| Multi-modalité fragmentée | Un seul endpoint OpenAI-compatible pour LLM + embeddings + audio |
| Coupure cloud | Tout reste local, Trust=0 inchangé |

---

## Config `gaia.json` (préparation, PAS encore active)

Ajouter dans `config/gaia.json` (source unique `gc.cfg`) :

```json
{
  "localai_enabled": false,
  "localai_base": "http://127.0.0.1:8080/v1",
  "localai_model": "agents-a1-q4",
  "localai_timeout_connect": 2,
  "localai_timeout_infer": 120,
  "localai_backends": ["llama.cpp", "whisper"]
}
```

- `localai_enabled: false` → le code lit la clé mais ne bascule PAS encore.
- `localai_base` → endpoint LocalAI (port 8080 par défaut, à confirmer à l'install).
- Modèles locaux référencés par nom de fichier `.gguf` (ex: `Agents-A1-abliterated-Q4_K.gguf`).

---

## Jalons L4.1 → L4.5

| Jalon | Contenu | Sortie |
|-------|---------|--------|
| **L4.1** | Install LocalAI (binaire ou container) sur Puissance + smoke test `/v1/models` | Endpoint local qui répond |
| **L4.2** | Charger 1 GGUF local (ex: un 8B déjà téléchargé) + `ollama` backend en parallèle | 2 backends, 1 API |
| **L4.3** | Brancher `core/gaia_common.ollama_chat` → wrapper `localai_chat` (compatible OpenAI) | Fallback Ollama→LocalAI sans casser l'existant |
| **L4.4** | UI : dropdown modèle lit `localai_model` + voyant LocalAI (vert=actif) | Choix visible sans redémarrage |
| **L4.5** | Basculer `localai_enabled: true` + valider battery sur les 21 apps | `localai_enabled: true` commité, TEST_LOG.md complété |

**Gate L4.5** : la batterie fonctionnelle (bench + smoke + review_loop) doit rester ≥ 20/20 avec LocalAI actif, sinon rollback `localai_enabled: false`.

---

## Liens utiles

- Projet : https://github.com/mudler/LocalAI
- Docs : https://localai.io/
- GGUF locaux utilisés : `Agents-A1-abliterated-Q4_K.gguf` (21,2 Go), `Laguna-S-2.1-abliterated-Q4_K.gguf` (118B — **trop gros pour 4070 Ti**, à évaluer sur noeud plus puissant)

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
