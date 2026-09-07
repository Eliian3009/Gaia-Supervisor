"""RAG Server — FastAPI pour le Mini-PC.

Expose les endpoints :
- POST /rag/search : Recherche sémantique
- POST /rag/index : Indexer un document
- GET /health : État du serveur
"""
from __future__ import annotations

import logging
from typing import Optional

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("rag_server")

# Configuration
QDRANT_URL = "http://127.0.0.1:6333"
OLLAMA_URL = "http://127.0.0.1:11434"
EMBEDDING_MODEL = "nomic-embed-text:latest"
COLLECTION_NAME = "gaia_rag"

app = FastAPI(title="Gaia RAG Server", version="3.0")


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


class IndexRequest(BaseModel):
    text: str
    source: Optional[str] = None


@app.get("/health")
async def health():
    return {"ok": True, "service": "rag_server"}


@app.post("/rag/search")
async def search(req: SearchRequest):
    """Recherche sémantique dans Qdrant."""
    try:
        # 1. Embedding de la query
        async with httpx.AsyncClient() as client:
            emb_resp = await client.post(
                f"{OLLAMA_URL}/api/embeddings",
                json={"model": EMBEDDING_MODEL, "prompt": req.query},
                timeout=30.0,
            )
            emb_resp.raise_for_status()
            embedding = emb_resp.json()["embedding"]

        # 2. Recherche Qdrant
        async with httpx.AsyncClient() as client:
            search_resp = await client.post(
                f"{QDRANT_URL}/collections/{COLLECTION_NAME}/points/search",
                json={
                    "vector": embedding,
                    "limit": req.top_k,
                    "with_payload": True,
                },
                timeout=20.0,
            )
            search_resp.raise_for_status()
            results = search_resp.json().get("result", [])

        return {
            "ok": True,
            "results": [
                {
                    "text": r.get("payload", {}).get("text", ""),
                    "score": r.get("score", 0.0),
                    "source": r.get("payload", {}).get("source"),
                }
                for r in results
            ],
        }
    except Exception as e:
        logger.error("Erreur search: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/rag/index")
async def index(req: IndexRequest):
    """Indexer un document dans Qdrant."""
    try:
        # 1. Embedding du texte
        async with httpx.AsyncClient() as client:
            emb_resp = await client.post(
                f"{OLLAMA_URL}/api/embeddings",
                json={"model": EMBEDDING_MODEL, "prompt": req.text},
                timeout=30.0,
            )
            emb_resp.raise_for_status()
            embedding = emb_resp.json()["embedding"]

        # 2. Upsert dans Qdrant
        import time
        async with httpx.AsyncClient() as client:
            upsert_resp = await client.put(
                f"{QDRANT_URL}/collections/{COLLECTION_NAME}/points",
                json={
                    "points": [
                        {
                            "id": int(time.time() * 1000),
                            "vector": embedding,
                            "payload": {"text": req.text, "source": req.source},
                        }
                    ]
                },
                timeout=20.0,
            )
            upsert_resp.raise_for_status()

        return {"ok": True, "message": "Document indexé"}
    except Exception as e:
        logger.error("Erreur index: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)