"""test_mocks.py — Mocks et fixtures pour les tests.

Fournit :
- MockOllama : Simule l'API Ollama
- MockQdrant : Simule l'API Qdrant
- Fixtures pytest réutilisables
"""
from __future__ import annotations

import json
import time
from typing import Any
from unittest.mock import MagicMock, patch

import pytest


class MockOllama:
    """Simule l'API Ollama."""

    def __init__(self, port: int = 11434):
        self.port = port
        self.models = {
            "qwen3:8b": {"size": 5.2, "modified": time.time()},
            "qwen3.8-27b-gaia": {"size": 17.0, "modified": time.time()},
            "nomic-embed-text:latest": {"size": 0.27, "modified": time.time()},
        }
        self.responses = {}

    def add_response(self, model: str, response: str, streaming: bool = False):
        """Ajoute une réponse simulée."""
        self.responses[model] = {"response": response, "streaming": streaming}

    def post_tags(self) -> dict:
        """GET /api/tags"""
        return {"models": [{"name": k} for k in self.models.keys()]}

    def post_generate(self, model: str, prompt: str, stream: bool = False) -> dict:
        """POST /api/generate"""
        if model not in self.models:
            raise ValueError(f"Model {model} not found")
        if model in self.responses:
            return self.responses[model]
        return {
            "model": model,
            "response": f"Réponse simulée pour: {prompt[:50]}...",
            "done": True,
        }

    def post_chat(self, model: str, messages: list) -> dict:
        """POST /api/chat"""
        if model not in self.models:
            raise ValueError(f"Model {model} not found")
        return {
            "model": model,
            "message": {"role": "assistant", "content": "Réponse de chat simulée"},
            "done": True,
        }

    def post_embeddings(self, model: str, prompt: str) -> dict:
        """POST /api/embeddings"""
        if model not in self.models:
            raise ValueError(f"Model {model} not found")
        return {"embedding": [0.1] * 768}


class MockQdrant:
    """Simule l'API Qdrant."""

    def __init__(self, port: int = 6333):
        self.port = port
        self.collections: dict[str, list[dict]] = {}

    def create_collection(self, name: str, vector_size: int = 768):
        """PUT /collections/{name}"""
        if name not in self.collections:
            self.collections[name] = []

    def upsert(self, collection: str, points: list[dict]):
        """PUT /collections/{name}/points"""
        if collection not in self.collections:
            self.create_collection(collection)
        self.collections[collection].extend(points)

    def search(self, collection: str, vector: list[float], limit: int = 5) -> dict:
        """POST /collections/{name}/points/search"""
        if collection not in self.collections:
            return {"result": []}
        results = self.collections[collection][:limit]
        return {
            "result": [
                {
                    "id": r["id"],
                    "score": 0.9 - (i * 0.1),
                    "payload": r.get("payload", {}),
                }
                for i, r in enumerate(results)
            ]
        }

    def get_collections(self) -> dict:
        """GET /collections"""
        return {"result": {"collections": [{"name": n} for n in self.collections.keys()]}}

    def health(self) -> dict:
        """GET /health"""
        return {"title": "qdrant - vector search engine", "version": "1.11.0"}


class MockFastAPI:
    """Simule le serveur FastAPI RAG."""

    def __init__(self, rag_server_url: str = "http://10.0.0.2:8000"):
        self.url = rag_server_url
        self.mock_ollama = MockOllama()
        self.mock_qdrant = MockQdrant()

    def post_rag_search(self, query: str, top_k: int = 5) -> dict:
        """POST /rag/search"""
        embedding = self.mock_ollama.post_embeddings("nomic-embed-text:latest", query)
        results = self.mock_qdrant.search("gaia_rag", embedding["embedding"], top_k)
        return {"ok": True, "results": results["result"]}

    def post_rag_index(self, text: str, source: str = None) -> dict:
        """POST /rag/index"""
        embedding = self.mock_ollama.post_embeddings("nomic-embed-text:latest", text)
        self.mock_qdrant.upsert(
            "gaia_rag",
            [{"id": int(time.time() * 1000), "vector": embedding["embedding"], "payload": {"text": text, "source": source}}],
        )
        return {"ok": True, "message": "Document indexé"}


# ─── Fixtures pytest ─────────────────────────────────────────────────────────


@pytest.fixture
def mock_ollama():
    """Fixture pour un mock Ollama."""
    return MockOllama()


@pytest.fixture
def mock_qdrant():
    """Fixture pour un mock Qdrant."""
    return MockQdrant()


@pytest.fixture
def mock_fastapi():
    """Fixture pour un mock FastAPI."""
    return MockFastAPI()


@pytest.fixture
def mock_ollama_with_response():
    """Fixture Ollama avec une réponse configurée."""
    ollama = MockOllama()
    ollama.add_response("qwen3:8b", "Bonjour ! Comment puis-je vous aider ?")
    return ollama


@pytest.fixture
def mock_qdrant_with_data():
    """Fixture Qdrant avec des données."""
    qdrant = MockQdrant()
    qdrant.create_collection("gaia_rag")
    qdrant.upsert(
        "gaia_rag",
        [
            {"id": 1, "vector": [0.1] * 768, "payload": {"text": "TRUST=0 est un principe de sécurité"}},
            {"id": 2, "vector": [0.2] * 768, "payload": {"text": "Gaia-Opal est une IA locale"}},
        ],
    )
    return qdrant


@pytest.fixture
def mock_requests_post():
    """Fixture pour mocker requests.post."""
    with patch("modules.vision_engine.requests.post") as mock_post:
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"response": "Mocked response"}
        mock_resp.raise_for_status = MagicMock()
        mock_post.return_value = mock_resp
        yield mock_post


# ─── Tests des mocks eux-mêmes ────────────────────────────────────────────────


class TestMockOllama:
    """Tests du mock Ollama."""

    def test_tags(self):
        ollama = MockOllama()
        tags = ollama.post_tags()
        assert len(tags["models"]) == 3

    def test_generate(self):
        ollama = MockOllama()
        result = ollama.post_generate("qwen3:8b", "Test prompt")
        assert "response" in result

    def test_generate_unknown_model(self):
        ollama = MockOllama()
        with pytest.raises(ValueError):
            ollama.post_generate("unknown-model", "Test")

    def test_embeddings(self):
        ollama = MockOllama()
        result = ollama.post_embeddings("nomic-embed-text:latest", "Test")
        assert len(result["embedding"]) == 768


class TestMockQdrant:
    """Tests du mock Qdrant."""

    def test_create_collection(self):
        qdrant = MockQdrant()
        qdrant.create_collection("test")
        assert "test" in qdrant.collections

    def test_upsert(self):
        qdrant = MockQdrant()
        qdrant.upsert("test", [{"id": 1, "vector": [0.1] * 768, "payload": {"text": "test"}}])
        assert len(qdrant.collections["test"]) == 1

    def test_search(self):
        qdrant = MockQdrant()
        qdrant.create_collection("test")
        qdrant.upsert("test", [{"id": 1, "vector": [0.1] * 768, "payload": {"text": "test"}}])
        results = qdrant.search("test", [0.1] * 768)
        assert len(results["result"]) == 1

    def test_search_empty(self):
        qdrant = MockQdrant()
        results = qdrant.search("nonexistent", [0.1] * 768)
        assert len(results["result"]) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])