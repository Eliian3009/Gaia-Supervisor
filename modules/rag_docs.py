"""rag_docs.py - M8 / Volume 23 : RAG documents LOCAL (Gaia-Supervisor).

Indexe tes documents (PDF, texte, Markdown, DOCX, PPTX, XLSX, HTML, RTF, EPUB...)
depuis gc.path('docs') (NORME : zero chemin en dur — tout derive de GAIA_BASE),
les decoupe en chunks, note la qualite de chaque chunk (rag_judge, sans LLM),
et permet de requeter les chunks pertinents pour une question. 100% offline,
aucune donnee externe.

Volume 23 — RAG Gaia (memoire documentaire du projet) :
- Zero chemin en dur : docs_dir=None -> gc.path('docs') (= cfg 'base_docs',
  derive de GAIA_BASE). L'index vit sous gc.path('memory')/rag_index.json.
- Recherche hybride : si les embeddings locaux (Ollama) sont disponibles
  (_embed_available()), l'index passe en mode 'embed' (semantique, cosinus) ;
  sinon il reste 'lexical' (BM25-like, Jaccard pondere) — le fallback token
  fonctionne sans embedding et la recherche ne tombe JAMAIS en panne.
- Citations sourcees : chaque resultat de recherche porte 'source' (chemin
  relatif du fichier d'origine, portable) — jamais de citation invente.

Le score d'un chunk face a une requete = rag_judge(chunk) * similarite_mots_cles.
Option: si Ollama est up, on peut formuler une reponse (cf supervisor /api/rag/query).

Dependances: fitz (PyMuPDF) pour les PDF, python-docx pour DOCX, markitdown (optionnel)
pour PPTX/XLSX/HTML/RTF/EPUB/MSG, sinon text/plain natif.
"""
import os
import re
import json
import time
from datetime import datetime

import gaia_common as gc

# chemins derives de GAIA_BASE via gc.path() (NORME : jamais de chemin en dur).
# Alias de compat (lecture seule) ; les fonctions re-resolvent a l'appel via
# _docs_dir()/_index_file() pour respecter les overrides runtime de config.
DOCS_DIR = str(gc.path("docs"))
INDEX_FILE = str(gc.path("memory") / "rag_index.json")

CHUNK_TOKENS = 220          # taille de chunk (tokens approx)
CHUNK_OVERLAP = 40          # recouvrement


def _docs_dir():
    """Dossier documents source — gc.path('docs') (cfg 'base_docs')."""
    return str(gc.path("docs"))


def _index_file():
    """Fichier d'index — gc.path('memory')/rag_index.json (jamais en dur)."""
    return str(gc.path("memory") / "rag_index.json")


def _gaia_base():
    """Racine Gaia (pour relativiser les chemins sources)."""
    return str(gc.GAIA_BASE)


# Extensions natives (extracteurs internes). Le reste -> MarkItDown (fallback).
_NATIVE_EXTS = (".txt", ".md", ".csv", ".json", ".log")

# Extensions que MarkItDown sait convertir (hors PDF géré par fitz + natifs).
_MARKITDOWN_EXTS = (
    ".pptx", ".xlsx", ".html", ".htm", ".rtf",
    ".epub", ".msg", ".xml", ".wav", ".mp3",
)


def _read_docx(path):
    """Extrait le texte d'un fichier DOCX via python-docx.

    Retourne le texte brut ou None si erreur.
    """
    try:
        import docx
        doc = docx.Document(path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        # Inclure aussi les tableaux
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text for cell in row.cells if cell.text.strip()]
                if row_text:
                    paragraphs.append(" | ".join(row_text))
        return "\n".join(paragraphs)
    except Exception:
        return None


def _read_pdf(path):
    """Extrait le texte d'un PDF via PyMuPDF (fitz)."""
    try:
        import fitz
        doc = fitz.open(path)
        txt = "\n".join(page.get_text() for page in doc)
        doc.close()
        return txt
    except Exception:
        return None


def _read_file(path):
    """Retourne le texte brut d'un fichier (pdf, texte, docx, ou markitdown).

    None si incompressible. MarkItDown est optionnel : si indisponible, seuls
    les formats natifs (pdf/txt/md/csv/json/log/docx) sont extraits — zéro regression.
    """
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == ".pdf":
            return _read_pdf(path)
        elif ext == ".docx":
            # python-docx natif (prioritaire)
            text = _read_docx(path)
            if text:
                return text
            # Fallback MarkItDown si disponible
            if ext in _MARKITDOWN_EXTS:
                try:
                    from markitdown_ingest import read as _md_read
                    return _md_read(path)
                except Exception:
                    pass
            return text
        elif ext in _NATIVE_EXTS:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                return f.read()
    except Exception:
        return None
    # Formats Office/HTML/RTF/EPUB/MSG -> MarkItDown (optionnel)
    if ext in _MARKITDOWN_EXTS:
        try:
            from markitdown_ingest import read as _md_read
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


def _ollama_http_base():
    """Base http://host:port Ollama depuis la config (NORME : une seule source,
    gc.ollama_host_port() — aucun host/port en dur ici)."""
    host, port = gc.ollama_host_port()
    return f"http://{host}:{port}"


def _embed_model_name():
    """Modele d'embedding depuis la config (defaut nomic-embed-text)."""
    global _EMBED_MODEL
    if _EMBED_MODEL is None:
        try:
            _EMBED_MODEL = gc.cfg("embedding_model", "nomic-embed-text:latest")
        except Exception:
            _EMBED_MODEL = "nomic-embed-text:latest"
    return _EMBED_MODEL


import functools

_EMBED_AVAIL_CACHE = {"ts": 0.0, "ok": False}
_EMBED_AVAIL_TTL = 5.0  # secondes — evite un ping Ollama a CHAQUE recherche


def _embed_available() -> bool:
    """Vrai si Ollama local repond (endpoint /api/tags).

    Cache TTL 5 s : le ping n'est plus fait a chaque appel de recherche
    (corrige freeze/attente de 1.5 s si Ollama lent)."""
    import time as _t
    now = _t.time()
    if now - _EMBED_AVAIL_CACHE["ts"] < _EMBED_AVAIL_TTL:
        return _EMBED_AVAIL_CACHE["ok"]
    try:
        import httpx
        r = httpx.get(f"{_ollama_http_base()}/api/tags", timeout=1.5)
        ok = r.status_code == 200
    except Exception:
        ok = False
    _EMBED_AVAIL_CACHE["ts"] = now
    _EMBED_AVAIL_CACHE["ok"] = ok
    return ok


@functools.lru_cache(maxsize=1024)
def _embed_texts_cached(texts_key: tuple) -> tuple:
    """Embeddings (cache LRU) — texts_key = tuple des textes + modele."""
    texts = list(texts_key)
    model = _embed_model_name()
    try:
        import httpx
        r = httpx.post(
            f"{_ollama_http_base()}/api/embed",
            json={"model": model, "input": texts},
            timeout=30,
        )
        if r.status_code != 200:
            return ()
        data = r.json()
        emb = data.get("embeddings") or []
        return tuple(tuple(e) for e in emb if e)
    except Exception:
        return ()


def _embed_texts(texts):
    """Vecteurs locaux via Ollama /api/embed (cache LRU). None si down."""
    model = _embed_model_name()
    key = tuple(texts) + (model,)
    res = _embed_texts_cached(key)
    if not res:
        return None
    return [list(e) for e in res]


def _cosine(a, b):
    """Similarite cosinus entre deux vecteurs."""
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = sum(x * x for x in a) ** 0.5
    nb = sum(y * y for y in b) ** 0.5
    return dot / (na * nb) if na and nb else 0.0


def index_docs(docs_dir=None):
    """Indexe tous les documents de 'docs_dir' (defaut : gc.path('docs')).

    Volume 23 :
    - docs_dir=None -> gc.path('docs') (cfg 'base_docs', derive de GAIA_BASE).
      ZERO chemin en dur, y compris pour le fichier d'index.
    - Recherche hybride : si les embeddings locaux sont dispo (_embed_available),
      les vecteurs sont ajoutes (mode 'embed', semantique) ; sinon l'index reste
      'lexical' (BM25-like) et la recherche fonctionne quand meme — le fallback
      token est le comportement par defaut sans embedding.
    - Citations sourcees : chaque chunk stocke 'source' (chemin relatif du
      fichier, portable).

    Retourne un resume : {n_docs, n_chunks, count (= n_chunks, compat),
    duree (s), mode, updated, docs_dir, index_file}.
    """
    t0 = time.time()
    if docs_dir is None:
        docs_dir = _docs_dir()
    entries, n_docs = _collect_entries(docs_dir)
    return _finalize_index(entries, n_docs, t0, docs_dir)


def _collect_entries(docs_dir) -> tuple:
    """Parcourt docs_dir et retourne (entries, n_docs) pour l'index RAG.

    Gère natifs + PDF (fitz) + DOCX (python-docx) + MarkItDown (pptx/xlsx/html/rtf/epub/msg/xml).
    Chaque chunk porte 'source' (chemin relatif, portable) pour les citations.
    """
    try:
        from rag_judge import judge
    except Exception:
        judge = None
    entries = []
    n_docs = 0
    if not os.path.isdir(docs_dir):
        os.makedirs(docs_dir, exist_ok=True)
    _SUPPORTED = (".pdf", ".docx", ".txt", ".md", ".csv", ".json", ".log")
    try:
        from markitdown_ingest import supported_extensions
        _SUPPORTED = _SUPPORTED + tuple(supported_extensions())
    except Exception:
        pass
    for root, _, files in os.walk(docs_dir):
        for fn in files:
            ext = os.path.splitext(fn)[1].lower()
            if ext not in _SUPPORTED:
                continue
            full = os.path.join(root, fn)
            text = _read_file(full)
            if not text or not text.strip():
                continue
            try:
                rel = os.path.relpath(full, _gaia_base())
            except ValueError:
                rel = os.path.basename(full)
            if rel.startswith(".."):
                rel = os.path.basename(full)
            n_docs += 1
            for idx, chunk in enumerate(_chunk_text(text)):
                base = judge(chunk) if judge else 0.5
                entries.append({
                    "src": rel,
                    "source": rel,
                    "chunk": idx,
                    "text": chunk,
                    "quality": round(base, 4),
                })
    return entries, n_docs


def _qdrant():
    """Module qdrant_index paresseux (anti-cycle : qdrant_index.search
    importe rag_docs._embed_texts). None si indisponible/offline."""
    try:
        from modules import qdrant_index
        return qdrant_index
    except Exception:
        return None


def _push_qdrant(entries):
    """V120 : pousse les chunks (avec embeddings) dans Qdrant si activé.

    Non bloquant : toute erreur Qdrant est ignorée (le JSON local reste la
    source de vérité). Retourne {ok, upserted} ou {ok: False}.
    """
    qd = _qdrant()
    if not qd or not qd.enabled():
        return {"ok": False, "reason": "qdrant_disabled"}
    chunks = [{"id": abs(hash(c.get("text", ""))), "text": c["text"],
               "embedding": c["vec"], "source": c.get("source", c.get("src", "")),
               "chunk_index": c.get("chunk", 0)}
              for c in entries if c.get("vec")]
    if not chunks:
        return {"ok": False, "reason": "no_embedding"}
    try:
        return qd.upsert(chunks)
    except Exception as e:
        return {"ok": False, f"reason": f"upsert_error: {e}"}


def _finalize_index(entries, n_docs, t0, docs_dir) -> dict:
    """Ajoute les embeddings (si Ollama up), écrit l'index JSON, retourne le résumé."""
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
            batch = texts[:200]  # garde-fou taille (batch Ollama)
            vecs = _embed_texts(batch)
            # compare avec la taille du BATCH (pas texts complet : sinon la
            # condition 200==2553 est toujours False -> mode lexical à tort)
            if vecs and len(vecs) == len(batch):
                for c, v in zip(entries[: len(vecs)], vecs):
                    c["vec"] = v
                index["mode"] = "embed"
    except Exception:
        pass
    idx_file = _index_file()
    os.makedirs(os.path.dirname(idx_file), exist_ok=True)
    tmp = idx_file + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=1)
    os.replace(tmp, idx_file)
    # V120 : push Qdrant optionnel (non bloquant, JSON local = source de vérité)
    qd_res = _push_qdrant(entries)
    return {
        "n_docs": n_docs,
        "n_chunks": len(entries),
        "count": len(entries),
        "duree": round(time.time() - t0, 3),
        "mode": index["mode"],
        "updated": index["updated"],
        "docs_dir": str(docs_dir),
        "index_file": idx_file,
        "qdrant": qd_res,
    }


def index_sources(dirs=None):
    """V121 (RAG multi-sources) : indexe plusieurs répertoires et fusionne.

    dirs = liste de chemins (ou noms gc.cfg). Défaut : [docs, vault, captures]
    si présents. Chaque chunk garde son 'source' d'origine. Utilise le même
    pipeline que index_docs (embeddings + JSON). Retourne le résumé global.
    """
    if dirs is None:
        cand = ["docs", "vault", "captures", "knowledge"]
        dirs = [gc.path(d) if hasattr(gc, "path") else d for d in cand]
    t0 = time.time()
    all_entries = []
    n_docs = 0
    for d in dirs:
        if d and os.path.isdir(d):
            e, nd = _collect_entries(d)
            all_entries.extend(e)
            n_docs += nd
    return _finalize_index(all_entries, n_docs, t0, "+".join(str(x) for x in dirs))


def ingest_capture(path, source_label=None):
    """V122 (RAG capture temps-réel) : indexe UN fichier capturé à la volée.

    Lut le fichier via _read_file (natif + PDF + DOCX + MarkItDown docx/pptx/...),
    chunk, et AJOUTE les chunks à l'index existant (append — pas de rebuild
    complet, donc temps-reel viable). Tente l'embedding si Ollama up.
    Retourne {ok, added, source}.
    """
    if not path or not os.path.isfile(path):
        return {"ok": False, "error": "fichier introuvable", "added": 0}
    text = _read_file(path)
    if not text or not text.strip():
        return {"ok": False, "error": "texte vide / illisible", "added": 0}
    rel = source_label or os.path.basename(path)
    try:
        rel = os.path.relpath(path, _gaia_base())
    except ValueError:
        pass
    if rel.startswith(".."):
        rel = os.path.basename(path)
    chunks = list(_chunk_text(text))
    if not chunks:
        return {"ok": False, "error": "aucun chunk", "added": 0}
    # embeddings (optionnels)
    vecs = None
    try:
        if _embed_available():
            vecs = _embed_texts(chunks[:200])
    except Exception:
        vecs = None
    new_entries = []
    for i, ch in enumerate(chunks):
        e = {"src": rel, "source": rel, "chunk": i, "text": ch, "quality": 0.5}
        if vecs and i < len(vecs):
            e["vec"] = vecs[i]
        new_entries.append(e)
    # append à l'index existant
    idx = _load_index()
    idx.setdefault("chunks", [])
    idx["chunks"].extend(new_entries)
    idx["count"] = len(idx["chunks"])
    idx["mode"] = "embed" if any("vec" in c for c in new_entries) else idx.get("mode", "lexical")
    idx["updated"] = datetime.now().isoformat(timespec="seconds")
    idx_file = _index_file()
    os.makedirs(os.path.dirname(idx_file), exist_ok=True)
    tmp = idx_file + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(idx, f, ensure_ascii=False, indent=1)
    os.replace(tmp, idx_file)
    # V122 : push Qdrant temps-réel (non bloquant)
    _push_qdrant(new_entries)
    return {"ok": True, "added": len(new_entries), "source": rel, "mode": idx["mode"]}


def _load_index():
    idx_file = _index_file()
    if os.path.exists(idx_file):
        try:
            with open(idx_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"count": 0, "chunks": []}


def query(q, top_k=5):
    """Alias rétrocompat — préférer docs_query (évite collision image_rag.query)."""
    return docs_query(q, top_k=top_k)


def docs_query(q, top_k=5):
    """Retourne les 'top_k' chunks les plus pertinents pour 'q'.

    Recherche hybride (Volume 23) :
    - Mode 'embed' : similarite COSINUS sur embeddings locaux (semantique) ;
      si le vecteur de requete est indisponible, bascule automatiquement sur
      le lexical pour ce chunk.
    - Mode 'lexical' : fallback BM25-like (Jaccard mots-cles) — toujours
      disponible, y compris sans Ollama/embedding.
    Score = similarity * quality. Tri decroissant.

    Citations sourcees : chaque resultat porte 'source' (chemin relatif du
    fichier d'origine, extrait de l'index — jamais invente) + 'src' (compat).

    V120 : si Qdrant active (qdrant_enabled) et disponible, la recherche
    semantique passe par lui (backend 'qdrant') ; toute erreur Qdrant
    retombe sur le hybride local (zero regression).
    """
    qd = _qdrant()
    if qd and qd.enabled():
        try:
            sr = qd.search(q, limit=top_k)
            if sr.get("ok"):
                return [{"src": r.get("source", ""), "source": r.get("source", ""),
                         "chunk": 0, "text": r["text"], "quality": None,
                         "score": r.get("score", 0.0), "mode": "qdrant"}
                        for r in sr.get("results", [])]
        except Exception:
            pass  # fallback local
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
    return [{"src": c["src"], "source": c.get("source", c["src"]),
             "chunk": c["chunk"], "text": c["text"],
             "quality": c.get("quality"), "score": round(s, 4), "mode": mode}
            for s, c in scored[:max(1, min(20, int(top_k)))]]


def rag_chat(question, history=None, top_k=4, model=None):
    """Chat RAG conversationnel — interroge les documents puis synthétise via Ollama.

    1. Recherche les chunks pertinents (docs_query)
    2. Construit un prompt contextuel avec l'historique + les passages
    3. Appelle ollama_chat pour synthétiser une réponse en français

    Args:
        question: question utilisateur
        history: liste [{"role": "user"|"assistant", "content": str}] (optionnel)
        top_k: nombre de chunks à récupérer
        model: modèle Ollama (défaut: gc.cfg('chat_model'))

    Retourne {ok, answer, sources, chunks, mode}
    """
    try:
        chunks = docs_query(question, top_k=top_k)
    except Exception as e:
        return {"ok": False, "error": f"recherche: {e}", "answer": "", "sources": []}

    if not chunks:
        return {
            "ok": True,
            "answer": "Je n'ai trouvé aucun document pertinent dans votre index. "
                      "Veuillez d'abord indexer des documents (onglet Importer).",
            "sources": [],
            "chunks": [],
            "mode": "none",
        }

    # Construire le contexte documentaire
    context_parts = []
    sources = []
    for i, c in enumerate(chunks, 1):
        src = c.get("source", c.get("src", "inconnu"))
        score = c.get("score", 0)
        context_parts.append(f"[Passage {i}] (source: {src}, pertinence: {score:.2f})\n{c['text']}")
        if src not in sources:
            sources.append(src)

    context_text = "\n\n".join(context_parts)

    # Construire les messages avec historique
    system_prompt = (
        "Tu est un assistant RAG francophone. Tu réponds UNIQUEMENT en t'appuyant "
        "sur les passages de documents fournis. Si les passages ne contiennent pas "
        "la réponse, dis-le honnêtement. Cite tes sources (nom du fichier). "
        "Réponds en français, de façon claire et concise."
    )

    messages = [{"role": "system", "content": system_prompt}]

    # Ajouter l'historique (limité aux 6 derniers échanges pour le contexte)
    if history:
        for h in history[-6:]:
            if isinstance(h, dict) and "role" in h and "content" in h:
                messages.append({"role": h["role"], "content": h["content"]})

    # Ajouter la question avec contexte
    user_message = (
        f"Contexte documentaire :\n{context_text}\n\n"
        f"Question : {question}\n\n"
        "Réponds en français en citant tes sources."
    )
    messages.append({"role": "user", "content": user_message})

    try:
        answer = gc.ollama_chat(
            messages,
            model=model,
            temperature=0.3,
            fallback=False,
        )
        if not answer:
            # Fallback: retourner les passages bruts si Ollama ne répond pas
            answer = (
                "Ollama n'a pas répondu. Voici les passages les plus pertinents :\n\n"
                + context_text[:1500]
            )
        return {
            "ok": True,
            "answer": answer,
            "sources": sources,
            "chunks": chunks,
            "mode": chunks[0].get("mode", "unknown") if chunks else "unknown",
        }
    except Exception as e:
        return {
            "ok": False,
            "error": str(e),
            "answer": f"Erreur lors de la synthèse : {e}",
            "sources": sources,
            "chunks": chunks,
        }


def index_info():
    idx = _load_index()
    return {"count": idx.get("count", 0), "updated": idx.get("updated"),
            "file": _index_file(), "docs_dir": _docs_dir()}
