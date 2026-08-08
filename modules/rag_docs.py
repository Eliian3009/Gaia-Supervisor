"""rag_docs.py - M8 : RAG documents LOCAL (Gaia-Supervisor).

Indexe tes documents (PDF, texte, Markdown, DOCX, PPTX, XLSX, HTML, RTF, EPUB...)
depuis gc.GAIA_BASE (NORME : jamais de chemin en dur), les decoupe en chunks,
note la qualite de chaque chunk (rag_judge, sans LLM), et permet de requeter
les chunks pertinents pour une question. 100% offline, aucune donnee externe.

Le score d'un chunk face a une requete = rag_judge(chunk) * similarite_mots_cles.
Option: si Ollama est up, on peut formater une reponse (cf supervisor /api/rag/query).

Dependances: fitz (PyMuPDF) pour les PDF, markitdown (optionnel) pour DOCX/PPTX/...
XLSX/HTML/RTF/EPUB/MSG, sinon text/plain natif.
"""
import os
import re
import json
import time
from datetime import datetime

import gaia_common as gc

# base derivee de GAIA_BASE (NORME : jamais de chemin en dur)
BASE_GAIA = gc.GAIA_BASE
DOCS_DIR = os.path.join(str(BASE_GAIA), "docs")
INDEX_FILE = os.path.join(str(BASE_GAIA), "memory", "rag_index.json")

CHUNK_TOKENS = 220          # taille de chunk (tokens approx)
CHUNK_OVERLAP = 40          # recouvrement

# markitdown (optionnel) : DOCX/PPTX/XLSX/HTML/EPUB... — offline, import gracieux
try:
    from markitdown_ingest import available as _md_available
    from markitdown_ingest import read as _md_read
    from markitdown_ingest import supported_extensions as _md_supported_extensions
except Exception:
    def _md_available():
        return False

    def _md_read(_path):
        return None

    def _md_supported_extensions():
        return set()

_NATIVE_TEXT_EXTS = (".txt", ".md", ".csv", ".json", ".log")
_INDEX_EXTENSIONS = frozenset(
    {".pdf", *_NATIVE_TEXT_EXTS, *_md_supported_extensions()}
)


def _read_file(path):
    """Retourne le texte brut d'un fichier (pdf, texte, markitdown). None si incompressible."""
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == ".pdf":
            import fitz  # PyMuPDF
            doc = fitz.open(path)
            txt = "\n".join(page.get_text() for page in doc)
            doc.close()
            return txt
        elif ext in _NATIVE_TEXT_EXTS:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                return f.read()
        elif ext in _md_supported_extensions() and _md_available():
            return _md_read(path)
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


# --- Embeddings LOCAUX via Ollama (100% prive, aucune donnee externe) ---
_EMBED_MODEL = None


def _embed_model_name():
    """Modele d'embedding depuis la config (defaut nomic-embed-text)."""
    global _EMBED_MODEL
    if _EMBED_MODEL is None:
        try:
            import gaia_common as gc
            _EMBED_MODEL = gc.cfg("embedding_model", "nomic-embed-text:latest")
        except Exception:
            _EMBED_MODEL = "nomic-embed-text:latest"
    return _EMBED_MODEL


def _embed_available() -> bool:
    """Vrai si Ollama local repond (endpoint /api/embed)."""
    try:
        import requests
        host = "127.0.0.1:11434"
        try:
            import gaia_common as gc
            host = gc.cfg("ollama_host", "127.0.0.1:11434")
        except Exception:
            pass
        r = requests.get(f"http://{host}/api/tags", timeout=1.5)
        return r.status_code == 200
    except Exception:
        return False


def _embed_texts(texts):
    """Vecteurs locaux via Ollama /api/embed. None si down."""
    try:
        import requests
        host = "127.0.0.1:11434"
        try:
            import gaia_common as gc
            host = gc.cfg("ollama_host", "127.0.0.1:11434")
        except Exception:
            pass
        r = requests.post(
            f"http://{host}/api/embed",
            json={"model": _embed_model_name(), "input": texts},
            timeout=30,
        )
        if r.status_code != 200:
            return None
        data = r.json()
        emb = data.get("embeddings") or []
        return [e for e in emb if e]
    except Exception:
        return None


def _cosine(a, b):
    """Similarite cosinus entre deux vecteurs."""
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = sum(x * x for x in a) ** 0.5
    nb = sum(y * y for y in b) ** 0.5
    return dot / (na * nb) if na and nb else 0.0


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
            if ext not in _INDEX_EXTENSIONS:
                continue
            full = os.path.join(root, fn)
            text = _read_file(full)
            if not text or not text.strip():
                continue
            try:
                rel = os.path.relpath(full, BASE_GAIA)
            except ValueError:
                rel = os.path.basename(full)  # docs hors base (autre lecteur) -> nom seul
            if rel.startswith(".."):
                rel = os.path.basename(full)  # docs hors base -> nom seul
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
        "mode": "lexical",
        "chunks": entries,
    }
    # Mode embeddings LOCAUX si Ollama up : ajoute les vecteurs (semantique)
    try:
        texts = [c["text"] for c in entries]
        if texts and _embed_available():
            vecs = _embed_texts(texts[:200])  # garde-fou taille
            if vecs and len(vecs) == len(texts):
                for c, v in zip(entries, vecs):
                    c["vec"] = v
                index["mode"] = "embed"
    except Exception:
        pass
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

    Mode 'embed' : similarite COSINUS sur embeddings locaux (semantique).
    Mode 'lexical' (fallback, Ollama down) : Jaccard mots-cles.
    Score = similarity * quality. Tri decroissant.
    """
    idx = _load_index()
    chunks = idx.get("chunks", [])
    mode = idx.get("mode", "lexical")
    q_vec = None
    if mode == "embed" and chunks:
        q_vec = _embed_texts([q])
        q_vec = q_vec[0] if q_vec else None
    q_tokens = _tokenize(q)
    scored = []
    for c in chunks:
        if mode == "embed" and q_vec and c.get("vec"):
            sim = _cosine(q_vec, c["vec"])
        else:
            sim = _similarity(q_tokens, _tokenize(c["text"]))
        score = sim * c.get("quality", 0.5)
        if score > 0:
            scored.append((score, c))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [{"src": c["src"], "chunk": c["chunk"], "text": c["text"],
             "quality": c.get("quality"), "score": round(s, 4), "mode": mode}
            for s, c in scored[:max(1, min(20, int(top_k)))]]


def index_info():
    idx = _load_index()
    return {"count": idx.get("count", 0), "updated": idx.get("updated"),
            "file": INDEX_FILE, "docs_dir": DOCS_DIR}
