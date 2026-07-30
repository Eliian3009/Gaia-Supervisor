"""rag_docs.py - M8 : RAG documents LOCAL (Gaia-Supervisor).

Indexe tes PDF / fichiers texte depuis gc.cfg("base", r"D:\Gaia"), les decoupe en chunks,
note la qualite de chaque chunk (rag_judge, sans LLM), et permet de requeter
les chunks pertinents pour une question. 100% offline, aucune donnee externe.

Le score d'un chunk face a une requete = rag_judge(chunk) * similarite_mots_cles.
Option: si Ollama est up, on peut formater une reponse (cf supervisor /api/rag/query).

Dependances: fitz (PyMuPDF) pour les PDF, sinon text/plain natif.
"""
import os
import re
import json
import time
from datetime import datetime

BASE_GAIA = r"D:\Gaia"
DOCS_DIR = os.path.join(BASE_GAIA, "docs")
INDEX_FILE = os.path.join(BASE_GAIA, "memory", "rag_index.json")

CHUNK_TOKENS = 220          # taille de chunk (tokens approx)
CHUNK_OVERLAP = 40          # recouvrement


def _read_file(path):
    """Retourne le texte brut d'un fichier (pdf ou texte). None si incompressible."""
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == ".pdf":
            import fitz  # PyMuPDF
            doc = fitz.open(path)
            txt = "\n".join(page.get_text() for page in doc)
            doc.close()
            return txt
        elif ext in (".txt", ".md", ".csv", ".json", ".log"):
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                return f.read()
    except Exception:
        return None
    return None


def _tokenize(text):
    return re.findall(r"\w+", (text or "").lower(), flags=re.UNICODE)


def _chunk_text(text, chunk_tokens=CHUNK_TOKENS, overlap=CHUNK_OVERLAP):
    toks = _tokenize(text)
    if not toks:
        return []
    chunks = []
    i = 0
    while i < len(toks):
        chunk = toks[i:i + chunk_tokens]
        if chunk:
            chunks.append(" ".join(chunk))
        i += max(1, chunk_tokens - overlap)
    return chunks


def _similarity(q_tokens, c_tokens):
    """Similarite mots-cles (Jaccard pondere par frequence). 0..1."""
    if not q_tokens or not c_tokens:
        return 0.0
    qs = {}
    for t in q_tokens:
        qs[t] = qs.get(t, 0) + 1
    cs = {}
    for t in c_tokens:
        cs[t] = cs.get(t, 0) + 1
    inter = sum(min(qs[t], cs[t]) for t in set(qs) & set(cs))
    denom = sum(qs.values())
    return inter / denom if denom else 0.0


def index_docs(docs_dir=DOCS_DIR):
    """Indexe tous les documents de 'docs_dir'. Retourne le nb de chunks indexes."""
    try:
        from rag_judge import judge
    except Exception:
        judge = None
    entries = []
    if not os.path.isdir(docs_dir):
        os.makedirs(docs_dir, exist_ok=True)
    for root, _, files in os.walk(docs_dir):
        for fn in files:
            ext = os.path.splitext(fn)[1].lower()
            if ext not in (".pdf", ".txt", ".md", ".csv", ".json", ".log"):
                continue
            full = os.path.join(root, fn)
            text = _read_file(full)
            if not text or not text.strip():
                continue
            rel = os.path.relpath(full, BASE_GAIA)
            for idx, chunk in enumerate(_chunk_text(text)):
                base = judge(chunk) if judge else 0.5
                entries.append({
                    "src": rel,
                    "chunk": idx,
                    "text": chunk,
                    "quality": round(base, 4),
                })
    index = {
        "updated": datetime.now().isoformat(timespec="seconds"),
        "count": len(entries),
        "chunks": entries,
    }
    os.makedirs(os.path.dirname(INDEX_FILE), exist_ok=True)
    tmp = INDEX_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=1)
    os.replace(tmp, INDEX_FILE)
    return len(entries)


def _load_index():
    if os.path.exists(INDEX_FILE):
        try:
            with open(INDEX_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"count": 0, "chunks": []}


def query(q, top_k=5):
    """Retourne les 'top_k' chunks les plus pertinents pour 'q'.
    Score = similarity(q, chunk) * quality. Tri decroissant."""
    idx = _load_index()
    chunks = idx.get("chunks", [])
    q_tokens = _tokenize(q)
    scored = []
    for c in chunks:
        sim = _similarity(q_tokens, _tokenize(c["text"]))
        score = sim * c.get("quality", 0.5)
        if score > 0:
            scored.append((score, c))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [{"src": c["src"], "chunk": c["chunk"], "text": c["text"],
             "quality": c.get("quality"), "score": round(s, 4)}
            for s, c in scored[:max(1, min(20, int(top_k)))]]


def index_info():
    idx = _load_index()
    return {"count": idx.get("count", 0), "updated": idx.get("updated"),
            "file": INDEX_FILE, "docs_dir": DOCS_DIR}
