# Maj1 — Stack LLM/RAG/Proxy pour Gaia-OS (modules "major v1")

Ce dossier regroupe les modules ajoutés lors de la session « Maj1 » sur la
branche `cursor/gaia-os-apps-fonctionnel-4a04`. Chaque module est **offline-ready**
(Ollama local) avec **fallback gracieux** si la lib tierce n'est pas installée.

## Modules livrés (déjà dans `modules/`)
| Fichier | Rôle | Lib tierce (à installer 1×) |
|---|---|---|
| `modules/vector_store.py` | Client Qdrant REST + embeddings Ollama | `ollama` (déjà là) |
| `modules/litellm_pipeline.py` | Routeur LLM unifié (Ollama local) + proxy auto | `litellm` |
| `modules/proxy_manager.py` | Gestion auto des proxies (cluster=direct) | — (stdlib) |
| `modules/instructor_pipeline.py` | Structured outputs Pydantic | `instructor`, `litellm` |
| `modules/outlines_pipeline.py` | Contraintes grammaire/JSON | `outlines` |
| `modules/dspy_pipeline.py` | Signatures + optimiseurs DSPy v2 | `dspy-ai` |
| `modules/crawl4ai_store.py` | Crawl → Qdrant (LLM local) | `crawl4ai` |

## Installation (1 fois, avec réseau)
```
pip install -r Maj1/requirements-maj1.txt
```
Ou par lib : `pip install litellm instructor outlines dspy-ai crawl4ai`

## Injection / vérification
```
python Maj1/inject_maj1.py
```
Le script vérifie que chaque module importe (même sans les libs) et génère un
rapport. Aucune modification du code existant n'est requise : les modules sont
autonomes et se branchent via `gaia_common.cfg()` (aucun chemin en dur).

## Norme respectée
- 100% local / offline (Ollama, Qdrant sur le cluster RJ45)
- Aucun chemin/IP en dur (tout via `cfg()`)
- Fallback non-crashant si lib absente
- Cluster : Mini-PC (head) / Puissance (power) / Tactile (touch) / Qdrant (vector)
