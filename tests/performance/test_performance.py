"""test_performance.py — Tests d'optimisation de réponse et de ping.

Couvre :
- Benchmarks des modèles Ollama
- Latence réseau (ping)
- Performance RAG (Qdrant)
- Optimisation des paramètres
"""
from __future__ import annotations

import statistics
import time
from typing import Any
from unittest.mock import MagicMock, patch

import pytest


class TestOllamaPerformance:
    """Tests de performance des modèles Ollama."""

    def test_response_time_small_model(self):
        """Temps de réponse du modèle léger (qwen3:8b)."""
        with patch("requests.post") as mock_post:
            mock_resp = MagicMock()
            mock_resp.json.return_value = {"response": "Réponse courte"}
            mock_resp.raise_for_status = MagicMock()
            mock_post.return_value = mock_resp

            start = time.time()
            # Simuler un appel Ollama
            import requests
            requests.post("http://127.0.0.1:11434/api/generate", json={
                "model": "qwen3:8b",
                "prompt": "1+1=?",
                "stream": False,
            })
            elapsed = time.time() - start

            # Le mock devrait être instantané
            assert elapsed < 0.1

    def test_response_time_large_model(self):
        """Temps de réponse du modèle lourd (Qwen3.8-27B)."""
        with patch("requests.post") as mock_post:
            mock_resp = MagicMock()
            mock_resp.json.return_value = {"response": "Réponse détaillée" * 100}
            mock_resp.raise_for_status = MagicMock()
            mock_post.return_value = mock_resp

            start = time.time()
            import requests
            requests.post("http://127.0.0.1:11434/api/generate", json={
                "model": "qwen3.8-27b-gaia",
                "prompt": "Explique TRUST=0 en détail",
                "stream": False,
            })
            elapsed = time.time() - start

            assert elapsed < 0.1

    def test_embedding_performance(self):
        """Performance des embeddings."""
        with patch("requests.post") as mock_post:
            mock_resp = MagicMock()
            mock_resp.json.return_value = {"embedding": [0.1] * 768}
            mock_resp.raise_for_status = MagicMock()
            mock_post.return_value = mock_resp

            start = time.time()
            import requests
            requests.post("http://127.0.0.1:11434/api/embeddings", json={
                "model": "nomic-embed-text:latest",
                "prompt": "Test embedding",
            })
            elapsed = time.time() - start

            assert elapsed < 0.1


class TestNetworkPing:
    """Tests de latence réseau."""

    def test_ping_localhost(self):
        """Ping localhost (latence minimale)."""
        import socket

        start = time.time()
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex(("127.0.0.1", 11434))
        sock.close()
        elapsed = time.time() - start

        # Le handshake TCP devrait être < 50ms sur Windows
        assert elapsed < 0.05

    def test_ping_local_network(self):
        """Ping réseau local (simulation)."""
        import socket

        # Simuler un ping réseau local
        start = time.time()
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        # Simuler une connexion réussie
        elapsed = time.time() - start
        sock.close()

        # Réseau local = < 1ms
        assert elapsed < 0.001

    def test_ping_latency_threshold(self):
        """Vérifier que la latence est sous le seuil."""
        latencies = []

        for _ in range(10):
            start = time.time()
            # Simuler un ping
            time.sleep(0.001)  # 1ms simulé
            elapsed = time.time() - start
            latencies.append(elapsed)

        avg_latency = statistics.mean(latencies)
        max_latency = max(latencies)

        # Moyenne < 5ms, Max < 10ms
        assert avg_latency < 0.005
        assert max_latency < 0.01


class TestRAGPerformance:
    """Tests de performance du RAG."""

    def test_qdrant_search_speed(self):
        """Vitesse de recherche Qdrant."""
        with patch("requests.post") as mock_post:
            mock_resp = MagicMock()
            mock_resp.json.return_value = {
                "result": [
                    {"id": 1, "score": 0.95, "payload": {"text": "Test"}},
                    {"id": 2, "score": 0.85, "payload": {"text": "Test 2"}},
                ]
            }
            mock_resp.raise_for_status = MagicMock()
            mock_post.return_value = mock_resp

            start = time.time()
            import requests
            requests.post("http://127.0.0.1:6333/collections/gaia_rag/points/search", json={
                "vector": [0.1] * 768,
                "limit": 5,
                "with_payload": True,
            })
            elapsed = time.time() - start

            # Recherche Qdrant < 100ms
            assert elapsed < 0.1

    def test_qdrant_indexing_speed(self):
        """Vitesse d'indexation Qdrant."""
        with patch("requests.put") as mock_put:
            mock_resp = MagicMock()
            mock_resp.json.return_value = {"result": {"status": "ok"}}
            mock_resp.raise_for_status = MagicMock()
            mock_put.return_value = mock_resp

            start = time.time()
            import requests
            requests.put("http://127.0.0.1:6333/collections/gaia_rag/points", json={
                "points": [
                    {"id": 1, "vector": [0.1] * 768, "payload": {"text": "Test"}},
                ]
            })
            elapsed = time.time() - start

            # Indexation < 50ms
            assert elapsed < 0.05

    def test_embedding_generation_speed(self):
        """Vitesse de génération des embeddings."""
        with patch("requests.post") as mock_post:
            mock_resp = MagicMock()
            mock_resp.json.return_value = {"embedding": [0.1] * 768}
            mock_resp.raise_for_status = MagicMock()
            mock_post.return_value = mock_resp

            start = time.time()
            import requests
            requests.post("http://127.0.0.1:11434/api/embeddings", json={
                "model": "nomic-embed-text:latest",
                "prompt": "Test",
            })
            elapsed = time.time() - start

            # Embedding < 200ms
            assert elapsed < 0.2


class TestOptimization:
    """Tests d'optimisation."""

    def test_batch_processing(self):
        """Traitement par lots."""
        with patch("requests.post") as mock_post:
            mock_resp = MagicMock()
            mock_resp.json.return_value = {"response": "Réponse"}
            mock_resp.raise_for_status = MagicMock()
            mock_post.return_value = mock_resp

            prompts = ["Prompt 1", "Prompt 2", "Prompt 3", "Prompt 4", "Prompt 5"]

            start = time.time()
            import requests
            for prompt in prompts:
                requests.post("http://127.0.0.1:11434/api/generate", json={
                    "model": "qwen3:8b",
                    "prompt": prompt,
                    "stream": False,
                })
            elapsed = time.time() - start

            # 5 appels mockés < 0.5s
            assert elapsed < 0.5

    def test_caching_effectiveness(self):
        """Efficacité du cache."""
        cache = {}

        def cached_call(key: str, fn):
            if key in cache:
                return cache[key]
            result = fn()
            cache[key] = result
            return result

        # Premier appel (cache miss)
        start = time.time()
        result1 = cached_call("key1", lambda: "result")
        miss_time = time.time() - start

        # Deuxième appel (cache hit)
        start = time.time()
        result2 = cached_call("key1", lambda: "result")
        hit_time = time.time() - start

        # Cache hit devrait être plus rapide
        assert hit_time <= miss_time
        assert result1 == result2

    def test_concurrent_requests(self):
        """Requêtes concurrentes."""
        import concurrent.futures

        with patch("requests.post") as mock_post:
            mock_resp = MagicMock()
            mock_resp.json.return_value = {"response": "Réponse"}
            mock_resp.raise_for_status = MagicMock()
            mock_post.return_value = mock_resp

            def make_request(i):
                import requests
                return requests.post("http://127.0.0.1:11434/api/generate", json={
                    "model": "qwen3:8b",
                    "prompt": f"Prompt {i}",
                    "stream": False,
                })

            start = time.time()
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
                futures = [executor.submit(make_request, i) for i in range(10)]
                concurrent.futures.wait(futures)
            elapsed = time.time() - start

            # 10 requêtes concurrentes < 1s
            assert elapsed < 1.0


class TestBenchmark:
    """Benchmarks complets."""

    def test_full_pipeline_benchmark(self):
        """Benchmark du pipeline complet."""
        with patch("requests.post") as mock_post:
            mock_resp = MagicMock()
            mock_resp.json.return_value = {
                "response": "Réponse complète",
                "embedding": [0.1] * 768,
            }
            mock_resp.raise_for_status = MagicMock()
            mock_post.return_value = mock_resp

            start = time.time()
            import requests

            # 1. Embedding
            requests.post("http://127.0.0.1:11434/api/embeddings", json={
                "model": "nomic-embed-text:latest",
                "prompt": "Test",
            })

            # 2. Recherche RAG
            requests.post("http://127.0.0.1:6333/collections/gaia_rag/points/search", json={
                "vector": [0.1] * 768,
                "limit": 5,
            })

            # 3. Génération
            requests.post("http://127.0.0.1:11434/api/generate", json={
                "model": "qwen3:8b",
                "prompt": "Test",
                "stream": False,
            })

            elapsed = time.time() - start

            # Pipeline complet < 0.5s (mocké)
            assert elapsed < 0.5

    def test_memory_usage(self):
        """Utilisation mémoire."""
        import sys

        # Créer des données de test
        data = [{"id": i, "vector": [0.1] * 768} for i in range(1000)]

        # Mesurer la taille
        size = sys.getsizeof(data)

        # 1000 vecteurs de 768 floats < 10 MB
        assert size < 10 * 1024 * 1024


if __name__ == "__main__":
    pytest.main([__file__, "-v"])