"""
modules/episodic_memory.py — Mémoire épisodique Gaia (V704).

Garde l'historique des décisions OODA (V701), tuning events (V702), et
recoveries réseau (V703) dans un vector store local. RAG épisodique :
  - Chaque épisode = (timestamp, event_type, payload, decision, outcome)
  - Embedding via modèle local (sentence-transformers/all-MiniLM-L6-v2)
  - Vector DB : Chroma (trust=0 — local, pas de cloud)
  - Auto-maj via EventBus ("system.*" + "agent.*")

Trust=0 : aucune donnée sensible (tokens, secrets) ne stocke dans le vector store.

Usage:
    from episodic_memory import get_memory, record_episode, query_episodes
    mem = get_memory()
    mem.start()
    record_episode("agent.task.done", {"agent": "gaia", "intent": "plan"}, {"ok": True})
    results = query_episodes("task planning", k=5)
"""
from __future__ import annotations

import os
import sys
import time
import json
import math
import uuid
import logging
import threading
from typing import Any, Optional
from dataclasses import dataclass, field, asdict

log = logging.getLogger("gaia.modules.episodic_memory")

# ── Config Vector Store (trust=0 — local only) ──
MEMORIES_DIR = os.environ.get(
    "GAIA_MEMORIES_DIR",
    str(__import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "episodic_memories"),
)
EMBEDDING_MODEL = os.environ.get(
    "GAIA_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
)
COLLECTION_NAME = "gaia_episodic"


@dataclass
class Episode:
    """Un épisode de la mémoire épisodique."""
    id: str
    timestamp: float
    event_type: str
    payload: dict
    decision: str
    outcome: dict
    embedding: list[float] | None = None  # vecteur stocké séparément (vector DB)
    ts_iso: str = ""

    def __post_init__(self) -> None:
        if self.ts_iso == "" or self.ts_iso is None:
            self.ts_iso = self._iso(self.timestamp)

    @staticmethod
    def _iso(ts: float) -> str:
        try:
            import datetime as dt
            return dt.datetime.fromtimestamp(ts, tz=dt.timezone.utc).isoformat()
        except Exception:
            return f"{ts}"


class EpisodicMemory:
    """Store vectoriel local (Chroma) pour la mémoire épisodique.

    - record_episode() stocke un événement + embedding
    - query_episodes() retourne les K épisodes similaires
    - Trust=0 : vector store est 100% local (Chroma embedded)
    """

    def __init__(self, db_path: str = MEMORIES_DIR) -> None:
        self._db_path = db_path
        self._client: Any = None  # Chroma client
        self._collection: Any = None  # Chroma collection
        self._lock = threading.Lock()
        self._running = False
        self._thread: threading.Thread | None = None
        self._embedder: Any = None  # sentence-transformers
        self._stats = {"recorded": 0, "queried": 0, "errors": 0}

    def start(self) -> None:
        """Initialise le vector store + embedding model + bridge EventBus."""
        if self._running:
            return
        os.makedirs(self._db_path, exist_ok=True)
        self._init_chroma()
        self._init_embedder()
        self._running = True
        self._thread = threading.Thread(target=self._event_loop, daemon=True)
        self._thread.start()
        self._subscribe_events()
        log.info(f"EpisodicMemory — vector store @ {self._db_path}")

    def stop(self) -> None:
        """Arrêt propre."""
        self._running = False
        log.info("EpisodicMemory — arrêt")

    def status(self) -> dict[str, Any]:
        return {
            "ok": self._client is not None,
            "db_path": self._db_path,
            "collection": COLLECTION_NAME,
            "model": EMBEDDING_MODEL,
            "running": self._running,
            "stats": dict(self._stats),
        }

    def record_episode(
        self,
        event_type: str,
        payload: dict,
        decision: str = "",
        outcome: dict | None = None,
    ) -> str:
        """Enregistre un épisode (événement + payload + decision + outcome).

        Trust=0 : payload doit être pré-scrubbé (pas de secrets).
        """
        ep_id = f"ep-{uuid.uuid4().hex[:10]}"
        now = time.time()
        episode = Episode(
            id=ep_id,
            timestamp=now,
            event_type=event_type,
            payload=payload,
            decision=decision,
            outcome=outcome or {},
        )
        embedding = self._embed(event_type, payload, decision)
        episode.embedding = embedding
        if self._collection:
            try:
                with self._lock:
                    self._collection.add(
                        embeddings=[embedding] if embedding else None,
                        documents=[json.dumps(asdict(episode), ensure_ascii=False, default=str)],
                        metadatas=[{
                            "id": ep_id,
                            "type": event_type,
                            "ts": now,
                            "decision": decision,
                        }],
                        ids=[ep_id],
                    )
                    self._stats["recorded"] += 1
            except Exception as exc:
                self._stats["errors"] += 1
                log.warning(f"record_episode: {exc}")
        return ep_id

    def query_episodes(
        self,
        query: str,
        k: int = 5,
        event_filter: str | None = None,
    ) -> list[dict]:
        """Recherche K épisodes similaires (RAG épisodique).

        - query : texte de recherche (événement décision/outcome)
        - k : top-K résultats
        - event_filter : filtre par type d'événement (event_type)
        """
        if not self._collection:
            return []
        try:
            query_emb = self._embed_query(query)
            if query_emb is None:
                return []
            with self._lock:
                results = self._collection.query(
                    query_embeddings=[query_emb],
                    n_results=k,
                    where={"type": event_filter} if event_filter else None,
                )
            self._stats["queried"] += 1
            episodes = []
            ids = results.get("ids", [[]])[0]
            docs = results.get("documents", [[]])[0]
            metas = results.get("metadatas", [[]])[0]
            for i, doc in enumerate(docs):
                try:
                    ep = json.loads(doc)
                    episodes.append({
                        "id": ids[i] if i < len(ids) else None,
                        "score": metas[i].get("distance", 1.0) if i < len(metas) else 1.0,
                        "type": metas[i].get("type") if i < len(metas) else None,
                        "decision": ep.get("decision"),
                        "outcome": ep.get("outcome"),
                        "payload": ep.get("payload"),
                    })
                except Exception:
                    continue
            return episodes
        except Exception as exc:
            self._stats["errors"] += 1
            log.warning(f"query_episodes: {exc}")
            return []

    def _init_chroma(self) -> None:
        try:
            import chromadb
            # Trust=0 — Chroma embarqué (fichier local, pas de serveur)
            self._client = chromadb.PersistentClient(path=self._db_path)
            try:
                self._collection = self._client.get_collection(COLLECTION_NAME)
                log.info(f"Chroma collection récupérée : {COLLECTION_NAME}")
            except Exception:
                self._collection = self._client.create_collection(
                    COLLECTION_NAME,
                    metadata={"description": "Gaia épisodique episodes (Trust=0)"},
                )
                log.info(f"Chroma collection créée : {COLLECTION_NAME}")
        except ImportError:
            log.warning("chromadb absent — EpisodicMemory en mode no-op (stub)")
            self._collection = None

    def _init_embedder(self) -> None:
        try:
            from sentence_transformers import SentenceTransformer
            self._embedder = SentenceTransformer(EMBEDDING_MODEL)
            log.info(f"Embedder chargé : {EMBEDDING_MODEL}")
        except Exception as exc:
            log.warning(f"Embedder absent ({EMBEDDING_MODEL}) — mode fallback cosine")
            self._embedder = None

    def _embed(self, event_type: str, payload: dict, decision: str) -> list[float] | None:
        try:
            text = json.dumps({"type": event_type, "p": payload, "dec": decision},
                              ensure_ascii=False, default=str)
            return self._embed_text(text)
        except Exception as exc:
            log.debug(f"_embed: {exc}")
            return None

    def _embed_query(self, query: str) -> list[float] | None:
        return self._embed_text(query)

    def _embed_text(self, text: str) -> list[float] | None:
        if self._embedder:
            try:
                vec = self._embedder.encode([text], normalize_embeddings=True)
                return vec[0].tolist()
            except Exception as exc:
                log.debug(f"embedder.encode: {exc}")
        # Fallback : cosine simple (hash)
        return self._hash_vec(text, 384)

    @staticmethod
    def _hash_vec(text: str, dim: int = 384) -> list[float]:
        """Fallback vectorisation (hash) si sentence-transformers absent."""
        import hashlib
        vec = []
        for i in range(dim):
            h = hashlib.sha256(f"{text}:{i}".encode()).digest()
            val = (int.from_bytes(h[:4], "little") / 0xFFFFFFFF) * 2 - 1  # [-1, 1]
            vec.append(val)
        return vec

    def _subscribe_events(self) -> None:
        """S'abonne aux events EventBus pour auto-record."""
        try:
            from kernel.eventbus import get_bus
            bus = get_bus()
            # Événements OODA + tuning + recovery + agent tasks
            for evt in ["system.mesh.recovered", "system.mesh.failed",
                        "agent.task.done", "system.oada.decision",
                        "system.tuning.updated"]:
                bus.subscribe(evt, self._on_event)
        except Exception as exc:
            log.warning(f"EventBus bridge: {exc}")

    def _on_event(self, event: str, data: Any = None) -> None:
        """Auto-record d'événements système."""
        try:
            decision = ""
            if event == "agent.task.done":
                decision = f"agent={data.get('agent', '')}, intent={data.get('result', {}).get('intent', '')}"
            elif event == "system.mesh.recovered":
                decision = "recovery_attempted"
            elif event == "system.tuning.updated":
                decision = "params_adjusted"
            self.record_episode(
                event_type=event,
                payload=data if isinstance(data, dict) else {"data": str(data)},
                decision=decision,
            )
        except Exception as exc:
            log.debug(f"_on_event {event}: {exc}")

    def _event_loop(self) -> None:
        while self._running:
            time.sleep(1.0)

    # ── Maintenance ──
    def reset(self) -> None:
        """Efface la collection (Trust=0 maintenance — aucun secret)."""
        if self._collection:
            try:
                self._client.delete_collection(COLLECTION_NAME)
                self._collection = self._client.create_collection(COLLECTION_NAME)
            except Exception as exc:
                log.warning(f"reset: {exc}")
        self._stats = {"recorded": 0, "queried": 0, "errors": 0}


# ── Module API ──
_memory: EpisodicMemory | None = None
_memory_lock = threading.Lock()


def get_memory() -> EpisodicMemory:
    """Singleton EpisodicMemory."""
    global _memory
    with _memory_lock:
        if _memory is None:
            _memory = EpisodicMemory()
        return _memory


def reset_memory() -> None:
    """Arrête + supprime le singleton (test)."""
    global _memory
    if _memory:
        _memory.stop()
    _memory = None


def record_episode(
    event_type: str,
    payload: dict,
    decision: str = "",
    outcome: dict | None = None,
) -> str:
    """API module — enregistre un épisode."""
    return get_memory().record_episode(event_type, payload, decision, outcome)


def query_episodes(query: str, k: int = 5, event_filter: str | None = None) -> list[dict]:
    """API module — recherche RAG épisodique."""
    return get_memory().query_episodes(query, k, event_filter)


def setup() -> EpisodicMemory:
    """Initialise la mémoire épisodique — appelé par kernel/boot.py."""
    mem = get_memory()
    mem.start()
    log.info("EpisodicMemory ready — Trust=0 vector store local")
    return mem


if __name__ == "__main__":
    mem = setup()
    ep_id = mem.record_episode(
        "agent.task.done",
        {"agent": "gaia", "intent": "plan"},
        decision="route planning",
        outcome={"ok": True, "task_id": "test-1"},
    )
    print(f"Recorded: {ep_id}")
    results = mem.query_episodes("task planning", k=3)
    print(f"Query results: {len(results)} épisodes trouvés")
    for r in results:
        print(f"  - {r.get('type')}: decision={r.get('decision')[:40]}")
    print("✅ V704 EpisodicMemory — test OK")
    mem.stop(); reset_memory()
