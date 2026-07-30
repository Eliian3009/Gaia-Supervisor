"""memory_store.py - M6 : Memoire & apprentissage LOCAL (Gaia-Supervisor).

Source UNIQUE de la memoire Gaia. Deux couches cohabitent :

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
from datetime import datetime

import gaia_common as gc  # NORME: source unique de config

# --- chemins (tous derives de GAIA_BASE via gaia_common) ---
MEM_DIR = gc.cfg("base_memory", r"D:\Gaia\memory")
MEM_FILE = os.path.join(MEM_DIR, "memory.json")
VAULT = os.path.abspath(os.path.join(MEM_DIR, "..", "memory_vault"))
INDEX_FILE = os.path.join(MEM_DIR, "m6_index.json")
PROFILE_DIR = os.path.join(MEM_DIR, "profiles")

EMBED_MODEL = gc.cfg("embedding_model", "nomic-embed-text")
EMBED_URL = gc.cfg("ollama_base", "http://127.0.0.1:11434") + "/v1/embeddings"
TOP_K = gc.cfg("rag_top_k", 4)
CHUNK_TOKENS = 200
CHUNK_OVERLAP = 30


# ===================== 1. SOUVENIRS (store leger) =====================

def _load():
    if os.path.exists(MEM_FILE):
        try:
            with open(MEM_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return []


def _save(items):
    os.makedirs(MEM_DIR, exist_ok=True)
    tmp = MEM_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    os.replace(tmp, MEM_FILE)


def _clear_for_test():
    """Vide le fichier de memoire (verification ad-hoc)."""
    _save([])


def remember(text, category="note", weight=1.0, sujet=None):
    """Ajoute un souvenir. 'weight' monte avec les retours positifs (M6).
    'sujet' lie le souvenir a une identite (pont memory <-> faces)."""
    text = (text or "").strip()
    if not text:
        return None
    item = {
        "id": int(time.time() * 1000),
        "text": text,
        "category": category,
        "weight": float(weight),
        "cree": datetime.now().isoformat(timespec="seconds"),
    }
    if sujet:
        item["sujet"] = str(sujet)
    items = _load()
    items.append(item)
    _save(items)
    return item


def recall(query, top_k=3):
    """Rappelle les 'top_k' souvenirs les plus pertinents.
    Score = rag_judge.judge(texte) * weight."""
    try:
        from rag_judge import judge
    except Exception:
        judge = None
    items = _load()
    scored = []
    for it in items:
        base = judge(it["text"]) if judge else 0.5
        score = base * max(0.1, it.get("weight", 1.0))
        scored.append((score, it))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [it for _, it in scored[:top_k]]


def reinforce(mem_id, delta=0.15):
    """Remonte le poids d'un souvenir (retour positif). Clamp [0.1, 5.0]."""
    items = _load()
    for it in items:
        if it.get("id") == mem_id:
            it["weight"] = max(0.1, min(5.0, it.get("weight", 1.0) + delta))
            _save(items)
            return it
    return None


def memory_list():
    return _load()


# ===================== 2. RAG VECTEUR (vault) =====================

def _embed(text):
    """Embedding via Ollama (nomic-embed-text). None si Ollama down."""
    import requests
    try:
        r = requests.post(EMBED_URL, json={"model": EMBED_MODEL, "input": text}, timeout=60)
        if r.status_code == 200:
            return r.json()["data"][0]["embedding"]
    except Exception:
        pass
    return None


def _tokenize(text):
    return re.findall(r"\w+", (text or "").lower(), flags=re.UNICODE)


def _chunk_text(text, chunk_tokens=CHUNK_TOKENS, overlap=CHUNK_OVERLAP):
    toks = _tokenize(text)
    if not toks:
        return []
    chunks, i = [], 0
    while i < len(toks):
        c = toks[i:i + chunk_tokens]
        if c:
            chunks.append(" ".join(c))
        i += max(1, chunk_tokens - overlap)
    return chunks


def _read_md(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read()
    except Exception:
        return None


def _cosine(a, b):
    import numpy as np
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na == 0 or nb == 0:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


def index_vault(vault_dir=VAULT):
    """Indexe le vault (INDEX.md + modules/*.md). Retourne le nb de chunks."""
    entries = []
    if not os.path.isdir(vault_dir):
        os.makedirs(vault_dir, exist_ok=True)
    files = [os.path.join(vault_dir, "INDEX.md")]
    mod_dir = os.path.join(vault_dir, "modules")
    if os.path.isdir(mod_dir):
        files += [os.path.join(mod_dir, f) for f in os.listdir(mod_dir) if f.endswith(".md")]
    for full in files:
        text = _read_md(full)
        if not text or not text.strip():
            continue
        rel = os.path.relpath(full, VAULT)
        for idx, ch in enumerate(_chunk_text(text)):
            emb = _embed(ch)
            if emb is None:
                continue  # Ollama down -> skip ce chunk
            entries.append({"src": rel, "chunk": idx, "text": ch, "emb": emb})
    index = {
        "updated": datetime.now().isoformat(timespec="seconds"),
        "model": EMBED_MODEL,
        "count": len(entries),
        "entries": entries,
    }
    os.makedirs(os.path.dirname(INDEX_FILE), exist_ok=True)
    tmp = INDEX_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False)
    os.replace(tmp, INDEX_FILE)
    return len(entries)


def _load_index():
    if os.path.exists(INDEX_FILE):
        try:
            with open(INDEX_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"count": 0, "entries": []}


def query(text, who=None, top_k=TOP_K):
    """Recherche les chunks pertinents (filtre optionnel par personne 'who')."""
    idx = _load_index()
    entries = idx.get("entries", [])
    if not entries:
        return []
    q_emb = _embed(text)
    if q_emb is None:
        return []  # Ollama down
    scored = []
    for e in entries:
        if who and who.lower() not in e["src"].lower() and who.lower() not in e["text"].lower():
            continue
        score = _cosine(q_emb, e["emb"])
        scored.append((score, e))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [{"src": e["src"], "chunk": e["chunk"], "text": e["text"], "score": round(s, 4)}
            for s, e in scored[:max(1, min(20, int(top_k)))]]


def index_info():
    idx = _load_index()
    return {"count": idx.get("count", 0), "updated": idx.get("updated"),
            "file": INDEX_FILE, "vault": VAULT}


# ===================== 3. PROFILS PAR INDIVIDU =====================

def learn(pref, who="default", kind="preference"):
    """Memorise une preference/util apprise pour une personne (profil JSON)."""
    os.makedirs(PROFILE_DIR, exist_ok=True)
    path = os.path.join(PROFILE_DIR, f"{who}.json")
    prof = {}
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                prof = json.load(f)
        except Exception:
            prof = {}
    prof.setdefault("learned", []).append({
        "kind": kind, "text": pref,
        "ts": datetime.now().isoformat(timespec="seconds"),
    })
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(prof, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)
    return len(prof["learned"])


def get_profile(who="default"):
    path = os.path.join(PROFILE_DIR, f"{who}.json")
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"learned": []}
