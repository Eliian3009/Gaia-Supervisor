"""
vector_store.py - Client Qdrant RAG pour Gaia-OS (100% offline).

Nœud prévu : qdrant (ROLE_VECTOR, IP 10.0.0.2, port 6333).
Embeddings : Ollama local (cfg("embedding_model") = nomic-embed-text:latest).

API utilisée (REST, sans SDK lourd) :
  - PUT    /collections/{name}                (création)
  - GET    /collections/{name}                (existence)
  - PUT    /collections/{name}/points         (upsert)
  - POST   /collections/{name}/points/search  (recherche)

Conforme NORME : aucun chemin/IP en dur (via gaia_common.cfg).
"""

import json
import time
import functools
from typing import Optional

try:
    import httpx
except Exception:
    httpx = None

try:
    from gaia_common import cfg
except Exception:
    def cfg(key, default=None):
        return default


# Client HTTP partage (pooling de connexions) vers Ollama — evite une
# nouvelle connexion a chaque appel d'embedding (gain de latence + pas de
# I/O bloquant redondant). Cree paresseusement, reutilise le pool.
_OLLAMA_CLIENT: Optional["httpx.Client"] = None


def _ollama_http_client() -> Optional["httpx.Client"]:
    global _OLLAMA_CLIENT
    if _OLLAMA_CLIENT is None and httpx is not None:
        _OLLAMA_CLIENT = httpx.Client(timeout=30.0)
    return _OLLAMA_CLIENT


@functools.lru_cache(maxsize=2048)
def _ollama_embed(text: str, model: Optional[str] = None) -> tuple:
    """Embedding via Ollama local (cfg("embedding_model") ou nomic par défaut).

    Resultat mis en cache (lru_cache) : meme texte+modele -> pas de 2e appel
    Ollama. Retourne un tuple (hashable) pour compatibilite lru_cache.
    """
    try:
        from gaia_common import cfg as _cfg
        base = _cfg("ollama_base", "http://127.0.0.1:11434")
        model = model or _cfg("embedding_model", "nomic-embed-text:latest")
    except Exception:
        base = "http://127.0.0.1:11434"
        model = model or "nomic-embed-text:latest"
    client = _ollama_http_client()
    try:
        if client is not None:
            r = client.post(f"{base}/api/embeddings",
                            json={"model": model, "prompt": text})
            r.raise_for_status()
            return tuple(r.json()["embedding"])
        # fallback urllib si httpx indispo
        import urllib.request
        url = f"{base}/api/embeddings"
        data = json.dumps({"model": model, "prompt": text}).encode()
        req = urllib.request.Request(url, data=data,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            return tuple(json.loads(resp.read().decode())["embedding"])
    except Exception:
        return ()


class QdrantStore:
    def __init__(self, url: Optional[str] = None, collection: str = "gaia_rag"):
        self.url = url or cfg("qdrant_url", "http://10.0.0.2:6333")
        self.collection = collection
        self._ensured = False

    def _req(self, method: str, path: str, payload: Optional[dict] = None, timeout: int = 20):
        url = f"{self.url}{path}"
        data = json.dumps(payload).encode() if payload is not None else None
        # proxy auto-sélectionné (cluster local = direct, externe = proxy)
        try:
            from proxy_manager import apply_to_env
            env = dict(os.environ)
            env.update(apply_to_env(url))
        except Exception:
            env = None
        req = urllib.request.Request(url, data=data, method=method,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode())

    def ensure_collection(self, vector_size: int = 768, distance: str = "Cosine"):
        """Crée la collection si absente (idempotent)."""
        try:
            self._req("GET", f"/collections/{self.collection}")
            self._ensured = True
            return True
        except urllib.error.HTTPError as e:
            if e.code == 404:
                self._req("PUT", f"/collections/{self.collection}",
                          {"vectors": {"size": vector_size, "distance": distance}})
                self._ensured = True
                return True
            raise
        except Exception:
            return False

    def upsert(self, texts: list, metas: Optional[list] = None, batch_size: int = 64):
        """Indexe des textes (embeddings Ollama). Retourne le nb indexé."""
        if not texts:
            return 0
        self.ensure_collection()
        points = []
        for i, t in enumerate(texts):
            vec = list(_ollama_embed(t))
            if not vec:
                continue
            meta = (metas[i] if metas and i < len(metas) else {})
            points.append({"id": int(time.time() * 1000) + i, "vector": vec,
                            "payload": {"text": t, **meta}})
        if not points:
            return 0
        for i in range(0, len(points), batch_size):
            chunk = points[i:i + batch_size]
            try:
                self._req("PUT", f"/collections/{self.collection}/points",
                          {"points": chunk})
            except Exception:
                return i
        return len(points)

    def search(self, query: str, top_k: int = 4) -> list:
        """Recherche sémantique. Retourne [{text, score, meta}]."""
        vec = list(_ollama_embed(query))
        if not vec:
            return []
        try:
            res = self._req("POST", f"/collections/{self.collection}/points/search",
                            {"vector": vec, "limit": top_k, "with_payload": True})
        except Exception:
            return []
        out = []
        for r in res.get("result", []):
            payload = r.get("payload", {})
            out.append({
                "text": payload.get("text", ""),
                "score": r.get("score", 0.0),
                "meta": {k: v for k, v in payload.items() if k != "text"},
            })
        return out

    def health(self) -> bool:
        try:
            self._req("GET", "/health")
            return True
        except Exception:
            return False


if __name__ == "__main__":
    s = QdrantStore()
    print("health:", s.health())
    print("collection ensured:", s.ensure_collection())
