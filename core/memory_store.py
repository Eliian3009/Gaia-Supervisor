"""memory_store.py - M6 : Memoire & apprentissage LOCAL (Gaia-Supervisor).

Source UNIQUE de la memoire Gaia. Trois couches cohabitent :

1. SOUVENIRS (store leger, mots-cles)
   - remember(text, category, weight, sujet) : ajoute un fait/retour
   - recall(query, top_k)                     : rappelle les plus pertinents
   - reinforce(mem_id, delta)                 : monte le poids (M6, feedback)
   Pondere par rag_judge (isolé, sans LLM). 'sujet' lie a une identite (pont faces).

2. RAG VECTEUR (vault perso)
   - index_vault()      : indexe D:\\Gaia\\memory_vault (INDEX.md + modules/*.md)
   - query(text, who)   : recherche cosine sur embeddings nomic-embed-text (Ollama)
   - index_info()       : etat de l'index
   Fallback silencieux si Ollama down (embeddings None -> skip).

3. PROFILS PAR INDIVIDU (personnalisation)
   - learn(pref, who)   : memorise une preference apprise pour une personne
   - get_profile(who)   : resume du profil

100% offline. Aucune donnee externe. NORME : chemins via gaia_common.
"""
import os
import re
import json
import time
import uuid
import threading
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


import gaia_common as gc  # NORME: source unique de config

_np = None
_requests = None


def _numpy():
    """Import différé de numpy (embeddings / cosine)."""
    global _np
    if _np is None:
        import numpy as _numpy_mod
        _np = _numpy_mod
    return _np


def _http():
    """Import différé de requests (Ollama embeddings)."""
    global _requests
    if _requests is None:
        import requests as _requests_mod
        _requests = _requests_mod
    return _requests



# --- Constantes (configurables via gaia_common) ---
_mem_cfg = gc.cfg("base_memory", "") or ""
MEM_DIR = Path(_mem_cfg) if _mem_cfg else (Path(gc.GAIA_BASE) / "memory")
MEM_FILE = MEM_DIR / "memory.json"
VAULT = (MEM_DIR.parent / "memory_vault").resolve()
INDEX_FILE = MEM_DIR / "m6_index.json"
PROFILE_DIR = MEM_DIR / "profiles"

EMBED_MODEL = gc.cfg("embedding_model", "nomic-embed-text")
OLLAMA_BASE = gc.cfg("ollama_base", "http://127.0.0.1:11434")
EMBED_URL = f"{OLLAMA_BASE.rstrip('/')}/v1/embeddings"
TOP_K = gc.cfg("rag_top_k", 4)
CHUNK_TOKENS = gc.cfg("chunk_tokens", 200)
CHUNK_OVERLAP = gc.cfg("chunk_overlap", 30)

# Bornes poids souvenirs
WEIGHT_MIN = gc.cfg("memory_weight_min", 0.1)
WEIGHT_MAX = gc.cfg("memory_weight_max", 5.0)
REINFORCE_DELTA = gc.cfg("memory_reinforce_delta", 0.15)

# Timeouts & limites
EMBED_TIMEOUT = gc.cfg("embed_timeout_sec", 15)  # court pour ne pas bloquer
EMBED_BATCH_SIZE = gc.cfg("embed_batch_size", 32)
MAX_TOP_K = 20
MIN_TOP_K = 1

# Verrous fichiers (process-wide)
_MEM_LOCK = threading.Lock()
_INDEX_LOCK = threading.Lock()
_PROFILE_LOCK = threading.Lock()

# Cache embeddings requetes (LRU simple)
_QUERY_EMBED_CACHE: Dict[str, List[float]] = {}
_MAX_CACHE_SIZE = 64


# ===================== 1. SOUVENIRS (store leger) =====================

def _load_mem() -> List[Dict[str, Any]]:
    """Charge memory.json (thread-safe). Compatible liste legacy ou enveloppe versionnée."""
    with _MEM_LOCK:
        if MEM_FILE.exists():
            try:
                with MEM_FILE.open("r", encoding="utf-8") as f:
                    raw = json.load(f)
                from core.version_meta import unwrap_payload

                payload, _ = unwrap_payload(raw)
                if isinstance(payload, list):
                    return payload
            except Exception:
                pass
    return []


def _save_mem(items: List[Dict[str, Any]]) -> None:
    """Sauvegarde atomique memory.json (thread-safe) avec métadonnées de version."""
    from core.version_meta import write_json_versioned

    MEM_DIR.mkdir(parents=True, exist_ok=True)
    with _MEM_LOCK:
        write_json_versioned(MEM_FILE, items)


def _clear_for_test() -> None:
    """Vide le fichier de memoire (usage test uniquement)."""
    _save_mem([])


def remember(text: str, category: str = "note", weight: float = 1.0, sujet: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """Ajoute un souvenir. 'weight' monte avec les retours positifs (M6).
    'sujet' lie le souvenir a une identite (pont memory <-> faces)."""
    text = (text or "").strip()
    if not text:
        return None
    item = {
        "id": str(uuid.uuid4()),  # UUID v4 -> pas de collision
        "text": text,
        "category": category,
        "weight": float(weight),
        "cree": datetime.now().isoformat(timespec="seconds"),
    }
    if sujet:
        item["sujet"] = str(sujet)
    items = _load_mem()
    items.append(item)
    _save_mem(items)
    return item


def recall(query: str, top_k: int = 3) -> List[Dict[str, Any]]:
    """Rappelle les 'top_k' souvenirs les plus pertinents.
    Score = rag_judge.judge(texte) * weight. Defaut 0.3 si judge indisponible."""
    try:
        from rag_judge import judge
    except Exception:
        judge = None

    items = _load_mem()
    if not items:
        return []

    scored: List[Tuple[float, Dict[str, Any]]] = []
    for it in items:
        base = judge(it["text"]) if judge else 0.3  # defaut plus prudent
        score = base * max(WEIGHT_MIN, it.get("weight", 1.0))
        scored.append((score, it))

    scored.sort(key=lambda x: x[0], reverse=True)
    k = max(MIN_TOP_K, min(MAX_TOP_K, int(top_k)))
    return [it for _, it in scored[:k]]


def reinforce(mem_id: str, delta: float = REINFORCE_DELTA) -> Optional[Dict[str, Any]]:
    """Remonte le poids d'un souvenir (retour positif). Clamp [WEIGHT_MIN, WEIGHT_MAX]."""
    items = _load_mem()
    for it in items:
        if it.get("id") == mem_id:
            it["weight"] = max(WEIGHT_MIN, min(WEIGHT_MAX, it.get("weight", 1.0) + delta))
            _save_mem(items)
            return it
    return None


def memory_list() -> List[Dict[str, Any]]:
    """Retourne tous les souvenirs (copie)."""
    return _load_mem()


# ===================== 2. RAG VECTEUR (vault) =====================

def _embed_batch(texts: List[str]) -> List[Optional[List[float]]]:
    """Embeddings par lot via Ollama. Retourne liste alignée (None si echec)."""
    if not texts:
        return []
    try:
        r = _http().post(
            EMBED_URL,
            json={"model": EMBED_MODEL, "input": texts},
            timeout=EMBED_TIMEOUT,
        )
        if r.status_code == 200:
            data = r.json()["data"]
            # Ollama renvoie dans l'ordre
            return [d["embedding"] for d in data]
    except Exception:
        pass
    return [None] * len(texts)


def _embed(text: str) -> Optional[List[float]]:
    """Embedding unique (avec cache LRU)."""
    if text in _QUERY_EMBED_CACHE:
        return _QUERY_EMBED_CACHE[text]
    res = _embed_batch([text])
    emb = res[0] if res else None
    if emb is not None:
        _QUERY_EMBED_CACHE[text] = emb
        if len(_QUERY_EMBED_CACHE) > _MAX_CACHE_SIZE:
            # suppression FIFO simple
            _QUERY_EMBED_CACHE.pop(next(iter(_QUERY_EMBED_CACHE)))
    return emb


def _tokenize(text: str) -> List[str]:
    """Tokenization basique Unicode (garde accents, apostrophes)."""
    # \w+ ne matche pas les accents en Python -> on utilise regex Unicode
    return re.findall(r"[^\W\d_]+", (text or "").lower(), flags=re.UNICODE)


def _chunk_text(text: str, chunk_tokens: int = CHUNK_TOKENS, overlap: int = CHUNK_OVERLAP) -> List[str]:
    """Decoupe en chunks de tokens avec chevauchement."""
    toks = _tokenize(text)
    if not toks:
        return []
    step = max(1, chunk_tokens - overlap)
    chunks = []
    for i in range(0, len(toks), step):
        c = toks[i:i + chunk_tokens]
        if c:
            chunks.append(" ".join(c))
    return chunks


def _read_md(path: Path) -> Optional[str]:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return None


def _cosine(a: _numpy().ndarray, b: _numpy().ndarray) -> float:
    """Cosine similarity entre deux vecteurs deja normalises (ou non)."""
    na = _numpy().linalg.norm(a)
    nb = _numpy().linalg.norm(b)
    if na == 0 or nb == 0:
        return 0.0
    return float(_numpy().dot(a, b) / (na * nb))


def index_vault(vault_dir: Optional[Path] = None) -> int:
    """Indexe le vault (INDEX.md + modules/*.md).
    Retourne le nombre de chunks indexes.
    Si Ollama indisponible -> n'ecrit PAS d'index partiel (retourne 0)."""
    vault = (vault_dir or VAULT).resolve()
    if not vault.is_dir():
        vault.mkdir(parents=True, exist_ok=True)

    files = [vault / "INDEX.md"]
    mod_dir = vault / "modules"
    if mod_dir.is_dir():
        files += [mod_dir / f for f in mod_dir.iterdir() if f.suffix == ".md"]

    all_chunks: List[Tuple[str, int, str]] = []  # (src_rel, chunk_idx, text)
    for full in files:
        text = _read_md(full)
        if not text or not text.strip():
            continue
        try:
            rel = full.relative_to(vault).as_posix()
        except ValueError:
            rel = full.name
        for idx, ch in enumerate(_chunk_text(text)):
            all_chunks.append((rel, idx, ch))

    if not all_chunks:
        # index vide mais valide
        index = {
            "updated": datetime.now().isoformat(timespec="seconds"),
            "model": EMBED_MODEL,
            "count": 0,
            "entries": [],
        }
        _write_index(index)
        return 0

    # Embeddings par lots
    texts = [c[2] for c in all_chunks]
    embeddings: List[Optional[List[float]]] = []
    for i in range(0, len(texts), EMBED_BATCH_SIZE):
        batch = texts[i:i + EMBED_BATCH_SIZE]
        embs = _embed_batch(batch)
        if any(e is None for e in embs):
            # Echec partiel -> on annule tout l'index (pas d'index corrompu)
            return 0
        embeddings.extend(embs)

    # Pre-normalisation pour cosine rapide
    entries = []
    for (src, idx, txt), emb in zip(all_chunks, embeddings):
        arr = _numpy().asarray(emb, dtype=_numpy().float32)
        norm = _numpy().linalg.norm(arr)
        if norm > 0:
            arr = arr / norm
        entries.append({"src": src, "chunk": idx, "text": txt, "emb": arr.tolist()})

    index = {
        "updated": datetime.now().isoformat(timespec="seconds"),
        "model": EMBED_MODEL,
        "count": len(entries),
        "entries": entries,
    }
    _write_index(index)
    return len(entries)


def _write_index(index: Dict[str, Any]) -> None:
    """Ecriture atomique index (thread-safe)."""
    INDEX_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = INDEX_FILE.with_suffix(".tmp")
    with _INDEX_LOCK:
        with tmp.open("w", encoding="utf-8") as f:
            json.dump(index, f, ensure_ascii=False)
        tmp.replace(INDEX_FILE)


def _load_index() -> Dict[str, Any]:
    """Charge l'index (thread-safe)."""
    with _INDEX_LOCK:
        if INDEX_FILE.exists():
            try:
                with INDEX_FILE.open("r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
    return {"count": 0, "entries": []}


def query(text: str, who: Optional[str] = None, top_k: int = TOP_K) -> List[Dict[str, Any]]:
    """Recherche les chunks pertinents (filtre optionnel par personne 'who').
    Retourne liste vide si index vide ou Ollama down."""
    idx = _load_index()
    entries = idx.get("entries", [])
    if not entries:
        return []

    q_emb = _embed(text)
    if q_emb is None:
        return []  # Ollama down -> pas de resultats

    q_arr = _numpy().asarray(q_emb, dtype=_numpy().float32)
    q_norm = _numpy().linalg.norm(q_arr)
    if q_norm > 0:
        q_arr = q_arr / q_norm

    who_lc = who.lower() if who else None
    scored: List[Tuple[float, Dict[str, Any]]] = []
    for e in entries:
        if who_lc:
            src_match = who_lc in e["src"].lower()
            txt_match = who_lc in e["text"].lower()
            if not (src_match or txt_match):
                continue
        e_arr = _numpy().asarray(e["emb"], dtype=_numpy().float32)
        score = float(_numpy().dot(q_arr, e_arr))  # deja normalises
        scored.append((score, e))

    scored.sort(key=lambda x: x[0], reverse=True)
    k = max(MIN_TOP_K, min(MAX_TOP_K, int(top_k)))
    return [
        {"src": e["src"], "chunk": e["chunk"], "text": e["text"], "score": round(s, 4)}
        for s, e in scored[:k]
    ]


def index_info() -> Dict[str, Any]:
    """Métadonnées de l'index."""
    idx = _load_index()
    return {
        "count": idx.get("count", 0),
        "updated": idx.get("updated"),
        "file": str(INDEX_FILE),
        "vault": str(VAULT),
        "model": idx.get("model", EMBED_MODEL),
    }


# ===================== 3. PROFILS PAR INDIVIDU =====================

def _sanitize_who(who: str) -> str:
    """Valide 'who' pour eviter path traversal."""
    # Autorise alphanum, tiret, underscore, point
    safe = re.sub(r"[^a-zA-Z0-9._-]", "_", who)
    # Empeche composants de chemin
    safe = safe.replace("..", "_").replace("/", "_").replace("\\", "_")
    return safe or "default"


def learn(pref: str, who: str = "default", kind: str = "preference") -> int:
    """Memorise une preference/util apprise pour une personne (profil JSON)."""
    who_safe = _sanitize_who(who)
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    path = PROFILE_DIR / f"{who_safe}.json"

    prof: Dict[str, Any] = {"learned": []}
    if path.exists():
        try:
            with path.open("r", encoding="utf-8") as f:
                prof = json.load(f)
        except Exception:
            prof = {"learned": []}

    prof.setdefault("learned", []).append({
        "kind": kind,
        "text": pref,
        "ts": datetime.now().isoformat(timespec="seconds"),
    })

    tmp = path.with_suffix(".tmp")
    with _PROFILE_LOCK:
        with tmp.open("w", encoding="utf-8") as f:
            json.dump(prof, f, ensure_ascii=False, indent=1)
        tmp.replace(path)
    return len(prof["learned"])


def get_profile(who: str = "default") -> Dict[str, Any]:
    """Retourne le profil complet d'une personne."""
    who_safe = _sanitize_who(who)
    path = PROFILE_DIR / f"{who_safe}.json"
    if path.exists():
        try:
            with path.open("r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"learned": []}