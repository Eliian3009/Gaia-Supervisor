"""
core/cache.py — Cache sémantique (Volume 27).

Évite les recomputations coûteuses (appels LLM) en mémorisant les réponses
déjà produites, et en les retrouvant même si la question est reformulée.

Principes :
- EMPREINTE : hash stable (sha256) de la requête normalisée -> hit exact O(1).
- SIMILARITÉ : si pas de hit exact, comparaison sémantique approchée
  (embeddings via gc si disponibles ; sinon similarité de Jaccard sur les
  tokens normalisés — 100 % local, zéro dépendance).
  Hit si similarité >= gc.cfg('cache_similarity', 0.9).
- TTL : chaque entrée expire après gc.cfg('cache_ttl', 3600) secondes.
  Invalidation automatique à la lecture + prune() explicite.
- PERSISTANCE : index JSON atomique via core.state_store (write_json/read_json)
  dans gc.path('cache') — AUCUN chemin en dur (NORME GAIA_BASE).
- QUOTAS : si kernel.budget.Budget est importable, les tokens économisés par
  les hits sont comptabilisés (tokens_saved).

Trust=0 : aucune sortie réseau ajoutée ; les embeddings ne sont utilisés que
si gc les expose déjà localement, et tout échec retombe silencieusement sur
la similarité lexicale.

Usage :
    from core.cache import SemanticCache
    c = SemanticCache()
    rep = c.get("quel temps fait-il ?")
    if rep is None:
        rep = appel_llm(...)
        c.put("quel temps fait-il ?", rep, tokens=320)
    print(c.hit_rate())

Signé : co-architecte (assistant) + utilisateur. Projet Gaia-Supervisor.
"""

from __future__ import annotations

import hashlib
import logging
import math
import re
import threading
import time
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

log = logging.getLogger("gaia.cache")

# --- dépendances internes tolérantes (module testable seul) ------------------
try:  # config + chemins (NORME : jamais de chemin en dur)
    from core import gaia_common as _gc
except Exception:  # pragma: no cover
    try:
        import gaia_common as _gc  # type: ignore
    except Exception:
        _gc = None

try:  # persistance atomique
    from core import state_store as _store
except Exception:  # pragma: no cover
    try:
        import state_store as _store  # type: ignore
    except Exception:
        _store = None

try:  # quotas (facultatif)
    from kernel.budget import Budget as _Budget
except Exception:  # pragma: no cover
    _Budget = None


DEFAULT_TTL = 3600          # secondes
DEFAULT_SIMILARITY = 0.9    # seuil de hit sémantique
DEFAULT_MAX_ENTRIES = 500   # bornage de l'index
CACHE_FILE = "semantic_cache.json"


def _cfg(key: str, default):
    """Lit une clé de config de façon tolérante (défaut si gc absent)."""
    if _gc is None:
        return default
    try:
        v = _gc.cfg(key, default)
        return default if v is None else v
    except Exception:
        return default


def _cache_dir() -> Path:
    """Répertoire du cache — dérivé de GAIA_BASE via gc.path('cache')."""
    if _gc is not None:
        try:
            return Path(_gc.path("cache"))
        except Exception:
            pass
    return Path.home() / ".gaia" / "cache"


_WORD_RE = re.compile(r"[0-9a-zà-öø-ÿ]+", re.IGNORECASE)
# Mots vides FR/EN les plus fréquents : ignorés pour la similarité.
_STOPWORDS = {
    "le", "la", "les", "un", "une", "des", "du", "de", "d", "l", "et", "ou",
    "est", "au", "aux", "en", "a", "à", "il", "elle", "on", "ce", "cet",
    "cette", "que", "qui", "quoi", "dans", "pour", "par", "sur", "fait",
    "faire", "the", "a", "an", "is", "of", "in", "to", "it", "and", "or",
}


def normalize(text: str) -> str:
    """Normalise une requête : minuscules, sans accents ni ponctuation, espaces
    compactés. Base de l'empreinte exacte ET de la tokenisation."""
    s = unicodedata.normalize("NFKD", str(text or ""))
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.lower()
    return " ".join(_WORD_RE.findall(s))


def fingerprint(text: str) -> str:
    """Empreinte stable (sha256 tronquée) d'une requête normalisée."""
    return hashlib.sha256(normalize(text).encode("utf-8")).hexdigest()[:32]


def tokens_of(text: str) -> List[str]:
    """Tokens significatifs (mots vides retirés ; jamais vide si possible)."""
    toks = normalize(text).split()
    keep = [t for t in toks if t not in _STOPWORDS]
    return keep or toks


def jaccard(a: List[str], b: List[str]) -> float:
    """Similarité de Jaccard sur des sacs de tokens (0.0 .. 1.0)."""
    sa, sb = set(a), set(b)
    if not sa or not sb:
        return 0.0
    inter = len(sa & sb)
    union = len(sa | sb)
    return inter / union if union else 0.0


def cosine(a: List[float], b: List[float]) -> float:
    """Cosinus entre deux vecteurs (0.0 si dimension incompatible/nulle)."""
    if not a or not b or len(a) != len(b):
        return 0.0
    num = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na <= 0 or nb <= 0:
        return 0.0
    return max(0.0, min(1.0, num / (na * nb)))


class SemanticCache:
    """Cache sémantique persistant, borné, à TTL.

    API :
        get(query, similarity=None)   -> str | None
        put(query, response, tokens=0, meta=None) -> str (empreinte)
        hit_rate()                    -> float (0.0 .. 1.0)
        stats()                       -> dict
        prune()                       -> int (entrées expirées supprimées)
        clear()                       -> None
        save() / load()               -> persistance explicite
    """

    def __init__(self, path: Optional[Any] = None, ttl: Optional[int] = None,
                 similarity: Optional[float] = None,
                 max_entries: Optional[int] = None,
                 budget: Optional[Any] = None, autosave: bool = True,
                 use_embeddings: Optional[bool] = None):
        self.path = Path(path) if path else (_cache_dir() / CACHE_FILE)
        self.ttl = int(ttl if ttl is not None else _cfg("cache_ttl", DEFAULT_TTL))
        self.similarity = float(
            similarity if similarity is not None
            else _cfg("cache_similarity", DEFAULT_SIMILARITY))
        self.max_entries = int(
            max_entries if max_entries is not None
            else _cfg("cache_max_entries", DEFAULT_MAX_ENTRIES))
        self.autosave = bool(autosave)
        self.use_embeddings = bool(
            use_embeddings if use_embeddings is not None
            else _cfg("cache_embeddings", False))
        self._lock = threading.RLock()
        self._entries: Dict[str, dict] = {}
        self._hits = 0
        self._misses = 0
        self._tokens_saved = 0
        # Quotas facultatifs (Volume 16)
        self.budget = budget
        if self.budget is None and _Budget is not None:
            try:
                self.budget = _Budget()
            except Exception:
                self.budget = None
        self.load()

    # ── Persistance (core.state_store, atomique) ─────────────────────
    def load(self) -> int:
        """Recharge l'index depuis le disque. Retourne le nombre d'entrées."""
        data = None
        if _store is not None:
            try:
                data = _store.read_json(self.path, default=None)
            except Exception as e:
                log.warning("cache: lecture impossible (%s)", e)
        if not isinstance(data, dict):
            return 0
        entries = data.get("entries")
        with self._lock:
            self._entries = {k: v for k, v in (entries or {}).items()
                             if isinstance(v, dict) and "response" in v}
            st = data.get("stats") or {}
            self._hits = int(st.get("hits", 0) or 0)
            self._misses = int(st.get("misses", 0) or 0)
            self._tokens_saved = int(st.get("tokens_saved", 0) or 0)
        self.prune()
        return len(self._entries)

    def save(self) -> Optional[Path]:
        """Écrit l'index (atomique). Ne lève jamais."""
        if _store is None:
            return None
        with self._lock:
            payload = {
                "entries": dict(self._entries),
                "stats": {"hits": self._hits, "misses": self._misses,
                          "tokens_saved": self._tokens_saved},
                "ttl": self.ttl,
                "similarity": self.similarity,
                "updated": time.time(),
            }
        try:
            return _store.write_json(self.path, payload)
        except Exception as e:
            log.warning("cache: écriture impossible (%s)", e)
            return None

    # ── Embeddings facultatifs (local uniquement, échec = silencieux) ─
    def _embed(self, text: str) -> Optional[List[float]]:
        if not self.use_embeddings or _gc is None:
            return None
        for name in ("embed", "ollama_embed", "embeddings"):
            fn = getattr(_gc, name, None)
            if not callable(fn):
                continue
            try:
                v = fn(text)
                if isinstance(v, dict):
                    v = v.get("embedding") or v.get("data")
                if isinstance(v, (list, tuple)) and v and isinstance(v[0], (int, float)):
                    return [float(x) for x in v]
            except Exception:
                return None
        return None

    # ── Lecture ──────────────────────────────────────────────────────
    def _expired(self, entry: dict, now: float) -> bool:
        ttl = entry.get("ttl", self.ttl)
        try:
            ttl = float(ttl)
        except (TypeError, ValueError):
            ttl = float(self.ttl)
        if ttl <= 0:
            return False  # ttl<=0 => jamais d'expiration
        return (now - float(entry.get("ts", 0))) > ttl

    def lookup(self, query: str, similarity: Optional[float] = None
               ) -> Tuple[Optional[dict], float]:
        """Cherche l'entrée la plus proche. Retourne (entrée|None, score)."""
        seuil = float(self.similarity if similarity is None else similarity)
        now = time.time()
        fp = fingerprint(query)
        toks = tokens_of(query)
        vec = self._embed(query)
        with self._lock:
            entry = self._entries.get(fp)
            if entry is not None and not self._expired(entry, now):
                return entry, 1.0
            best, best_score = None, 0.0
            perimes = []
            for key, e in self._entries.items():
                if self._expired(e, now):
                    perimes.append(key)  # invalidation automatique (TTL)
                    continue
                score = 0.0
                if vec is not None and e.get("vector"):
                    score = cosine(vec, e.get("vector") or [])
                if score <= 0.0:
                    score = jaccard(toks, e.get("tokens_lex") or [])
                if score > best_score:
                    best, best_score = e, score
            for key in perimes:
                self._entries.pop(key, None)
            if best is not None and best_score >= seuil:
                return best, best_score
            return None, best_score

    def get(self, query: str, similarity: Optional[float] = None,
            default=None):
        """Réponse cachée pour `query` (hit exact ou sémantique), sinon default."""
        entry, score = self.lookup(query, similarity)
        with self._lock:
            if entry is None:
                self._misses += 1
                return default  # pas d'écriture disque sur un miss (perf)
            self._hits += 1
            entry["hits"] = int(entry.get("hits", 0)) + 1
            entry["last"] = time.time()
            entry["score"] = round(float(score), 4)
            saved = int(entry.get("tokens", 0) or 0)
            self._tokens_saved += saved
            budget = self.budget
        if saved and budget is not None:
            try:  # tokens économisés = quota rendu (jamais bloquant)
                budget.register_call()
            except Exception:
                pass
        if self.autosave:
            self.save()
        return entry.get("response", default)

    # ── Écriture ─────────────────────────────────────────────────────
    def put(self, query: str, response: Any, tokens: int = 0,
            meta: Optional[dict] = None, ttl: Optional[int] = None) -> str:
        """Mémorise une réponse. Retourne l'empreinte de la requête."""
        fp = fingerprint(query)
        now = time.time()
        entry = {
            "query": str(query),
            "response": response,
            "tokens": int(tokens or 0),
            "ts": now,
            "last": now,
            "hits": 0,
            "ttl": int(ttl if ttl is not None else self.ttl),
            "tokens_lex": tokens_of(query),   # sac de tokens (similarité)
            "meta": dict(meta or {}),
        }
        vec = self._embed(query)
        if vec:
            entry["vector"] = vec
        with self._lock:
            self._entries[fp] = entry
            self._bound()
        if self.autosave:
            self.save()
        return fp

    def _bound(self):
        """Borne l'index : purge expirés puis LRU si dépassement."""
        now = time.time()
        self._entries = {k: v for k, v in self._entries.items()
                         if not self._expired(v, now)}
        if self.max_entries > 0 and len(self._entries) > self.max_entries:
            ordered = sorted(self._entries.items(),
                             key=lambda kv: kv[1].get("last", 0))
            for k, _ in ordered[:len(self._entries) - self.max_entries]:
                self._entries.pop(k, None)

    # ── Entretien & stats ────────────────────────────────────────────
    def prune(self) -> int:
        """Supprime les entrées expirées. Retourne le nombre supprimé."""
        with self._lock:
            before = len(self._entries)
            self._bound()
            removed = before - len(self._entries)
        if removed and self.autosave:
            self.save()
        return removed

    def clear(self) -> None:
        """Vide le cache (mémoire + disque) et remet les stats à zéro."""
        with self._lock:
            self._entries = {}
            self._hits = 0
            self._misses = 0
            self._tokens_saved = 0
        self.save()

    def hit_rate(self) -> float:
        """Taux de réussite (hits / (hits + misses)), 0.0 si aucun accès."""
        with self._lock:
            total = self._hits + self._misses
            return (self._hits / total) if total else 0.0

    def tokens_saved(self) -> int:
        with self._lock:
            return self._tokens_saved

    def __len__(self) -> int:
        with self._lock:
            return len(self._entries)

    def stats(self) -> dict:
        with self._lock:
            d = {
                "entries": len(self._entries),
                "hits": self._hits,
                "misses": self._misses,
                "hit_rate": round(self.hit_rate(), 4),
                "tokens_saved": self._tokens_saved,
                "ttl": self.ttl,
                "similarity": self.similarity,
                "max_entries": self.max_entries,
                "path": str(self.path),
                "embeddings": self.use_embeddings,
                "budget": bool(self.budget),
            }
        return d


_default: Optional[SemanticCache] = None


def get_cache() -> SemanticCache:
    """Instance partagée (paresseuse) du cache sémantique."""
    global _default
    if _default is None:
        _default = SemanticCache()
    return _default


__all__ = ["SemanticCache", "get_cache", "fingerprint", "normalize",
           "tokens_of", "jaccard", "cosine"]
