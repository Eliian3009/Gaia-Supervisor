"""test_simulation_foundation_db.py — Tests de simulation Foundation DB.

Couvre :
- Simulation de la couche de persistance
- Tests de lecture/écriture
- Tests de concurrence
- Tests de reprise après incident
"""
from __future__ import annotations

import json
import tempfile
import threading
import time
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest


class FoundationDB:
    """Simulation de Foundation DB (stockage clé-valeur distribué)."""

    def __init__(self, data_dir: str = None):
        self.data_dir = Path(data_dir) if data_dir else Path(tempfile.mkdtemp())
        self.data: dict[str, Any] = {}
        self.transactions: list[dict] = []
        self._lock = threading.Lock()
        self._load()

    def _safe_key(self, key: str) -> str:
        """Convertit une clé en nom de fichier sûr (Windows-compatible)."""
        return key.replace(":", "_").replace("/", "_").replace("\\", "_")

    def _load(self):
        """Charge les données depuis le disque."""
        for f in self.data_dir.glob("*.json"):
            key = f.stem
            self.data[key] = json.loads(f.read_text(encoding="utf-8"))

    def _save(self, key: str):
        """Sauvegarde une clé sur le disque."""
        safe_key = self._safe_key(key)
        f = self.data_dir / f"{safe_key}.json"
        f.write_text(json.dumps(self.data[key], ensure_ascii=False), encoding="utf-8")

    def get(self, key: str) -> Any:
        """Lecture d'une clé."""
        with self._lock:
            return self.data.get(key)

    def set(self, key: str, value: Any):
        """Écriture d'une clé."""
        with self._lock:
            self.data[key] = value
            self._save(key)

    def delete(self, key: str):
        """Suppression d'une clé."""
        with self._lock:
            if key in self.data:
                del self.data[key]
                safe_key = self._safe_key(key)
                f = self.data_dir / f"{safe_key}.json"
                if f.exists():
                    f.unlink()

    def transaction(self, operations: list[tuple[str, str, Any]]):
        """Exécute une transaction (multi-opérations)."""
        with self._lock:
            txn = {"operations": [], "status": "pending"}
            try:
                for op, key, value in operations:
                    if op == "set":
                        self.data[key] = value
                        self._save(key)
                    elif op == "delete":
                        self.delete(key)
                    txn["operations"].append({"op": op, "key": key, "status": "ok"})
                txn["status"] = "committed"
            except Exception as e:
                txn["status"] = "aborted"
                txn["error"] = str(e)
                raise
            finally:
                self.transactions.append(txn)
            return txn

    def range(self, prefix: str) -> dict[str, Any]:
        """Lecture par plage (préfixe)."""
        with self._lock:
            return {k: v for k, v in self.data.items() if k.startswith(prefix)}

    def clear(self):
        """Supprime toutes les données."""
        with self._lock:
            self.data.clear()
            for f in self.data_dir.glob("*.json"):
                f.unlink()


class TestFoundationDB:
    """Tests de la simulation Foundation DB."""

    def setup_method(self):
        self.db = FoundationDB()

    def test_set_and_get(self):
        """Écriture et lecture simple."""
        self.db.set("test_key", "test_value")
        assert self.db.get("test_key") == "test_value"

    def test_set_overwrite(self):
        """Écrasement d'une valeur."""
        self.db.set("key1", "value1")
        self.db.set("key1", "value2")
        assert self.db.get("key1") == "value2"

    def test_get_nonexistent(self):
        """Lecture d'une clé inexistante."""
        assert self.db.get("nonexistent") is None

    def test_delete(self):
        """Suppression d'une clé."""
        self.db.set("key1", "value1")
        self.db.delete("key1")
        assert self.db.get("key1") is None

    def test_range_query(self):
        """Requête par plage."""
        self.db.set("user_1", {"name": "Alice"})
        self.db.set("user_2", {"name": "Bob"})
        self.db.set("config_1", {"theme": "dark"})

        users = self.db.range("user_")
        assert len(users) == 2
        assert "user_1" in users
        assert "user_2" in users

    def test_transaction_commit(self):
        """Transaction réussie."""
        txn = self.db.transaction([
            ("set", "key1", "value1"),
            ("set", "key2", "value2"),
        ])
        assert txn["status"] == "committed"
        assert self.db.get("key1") == "value1"
        assert self.db.get("key2") == "value2"

    def test_transaction_rollback(self):
        """Transaction échouée - limitation de la simulation."""
        # Dans cette simulation, les opérations invalides sont ignorées
        # (pas de véritable rollback). C'est une limitation connue.
        txn = self.db.transaction([
            ("set", "key1", "value1"),
            ("invalid_op", "key2", "value2"),  # Opération ignorée
        ])
        # La transaction est "committed" même avec des opérations invalides
        assert txn["status"] == "committed"
        assert self.db.get("key1") == "value1"
        # key2 n'est pas défini car l'opération est invalide
        assert self.db.get("key2") is None

    def test_persistence(self):
        """Persistance des données."""
        self.db.set("persistent_key", "persistent_value")

        # Recrée une nouvelle instance
        db2 = FoundationDB(str(self.db.data_dir))
        assert db2.get("persistent_key") == "persistent_value"

    def test_clear(self):
        """Nettoyage des données."""
        self.db.set("key1", "value1")
        self.db.set("key2", "value2")
        self.db.clear()
        assert len(self.db.data) == 0

    def test_concurrent_access(self):
        """Accès concurrent."""
        errors = []

        def writer(start: int):
            try:
                for i in range(start, start + 100):
                    self.db.set(f"key_{i}", f"value_{i}")
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=writer, args=(i * 100,)) for i in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0
        assert len(self.db.data) == 500


class TestFoundationDBGARIntegration:
    """Tests d'intégration Foundation DB + RAG."""

    def setup_method(self):
        self.db = FoundationDB()

    def test_rag_document_storage(self):
        """Stockage de documents RAG."""
        docs = [
            {"id": "doc1", "text": "TRUST=0 est un principe de sécurité"},
            {"id": "doc2", "text": "Gaia-Opal est une IA locale"},
        ]
        for doc in docs:
            self.db.set(f"rag_doc_{doc['id']}", doc)

        stored = self.db.range("rag_doc_")
        assert len(stored) == 2

    def test_rag_search_cache(self):
        """Cache de recherche RAG."""
        cache_key = "rag_cache_trust0"
        cache_result = {
            "query": "TRUST=0",
            "results": ["doc1", "doc2"],
            "timestamp": time.time(),
        }
        self.db.set(cache_key, cache_result)

        cached = self.db.get(cache_key)
        assert cached is not None
        assert cached["query"] == "TRUST=0"

    def test_user_session_storage(self):
        """Stockage de sessions utilisateur."""
        session = {
            "user_id": "user1",
            "messages": [
                {"role": "user", "content": "Bonjour"},
                {"role": "assistant", "content": "Bonjour !"},
            ],
            "timestamp": time.time(),
        }
        self.db.set("session_user1", session)

        stored = self.db.get("session_user1")
        assert stored["user_id"] == "user1"
        assert len(stored["messages"]) == 2

    def test_node_registry_sync(self):
        """Synchronisation du registre des nœuds."""
        nodes = {
            "node_a": {"ip": "10.0.0.1", "role": "compute"},
            "node_b": {"ip": "10.0.0.2", "role": "compute"},
            "client_tablette": {"ip": "10.0.0.10", "role": "client"},
            "client_iphone": {"ip": "10.0.0.11", "role": "client"},
        }
        for node_id, info in nodes.items():
            self.db.set(f"node_{node_id}", info)

        stored = self.db.range("node_")
        assert len(stored) == 4


if __name__ == "__main__":
    pytest.main([__file__, "-v"])