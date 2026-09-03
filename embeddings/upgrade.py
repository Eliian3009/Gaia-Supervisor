# -*- coding: utf-8 -*-
"""embeddings/upgrade.py — ré-indexe le corpus RAG avec Qwen3-Embedding-0.6B GGUF.

Remplace l'indexation e5-small (rag/index.py, table 'notes') par
des embeddings hf.co/Qwen/Qwen3-Embedding-0.6B-GGUF via l'API Ollama
/api/embeddings. Stocke dans une nouvelle table LanceDB 'notes_qwen'
(l'ancienne table 'notes' n'est pas touchée).

Usage : python embeddings/upgrade.py [--retry]
"""
import argparse
import os
import sys
import urllib.request
import json as _json

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from core import gaia_common as gc  # noqa: E402

BASE = os.path.join(str(gc.cfg("base") or gc.GAIA_BASE), "rag")
DB_PATH = os.path.join(BASE, "db")
_mini = gc.cfg("node_minipc_ip", "10.0.0.2")
OLLAMA_EMBED_URL = os.environ.get(
    "GAIA_OLLAMA_EMBED_URL",
    str(gc.cfg("ollama_embed_url") or f"http://{_mini}:11434/api/embeddings"),
)
MODEL_NAME = os.environ.get(
    "GAIA_EMBED_MODEL",
    str(gc.cfg("embed_model") or "hf.co/Qwen/Qwen3-Embedding-0.6B-GGUF:Q8_0"),
)
E5_DIM = 384  # intfloat/multilingual-e5-small

CHUNK_SIZE = 500
OVERLAP = 50


def _default_sources():
    configured = gc.cfg("embed_sources")
    if configured:
        return list(configured)
    srcs = [
        str(gc.cfg("base_memory") or (gc.GAIA_BASE / "memory")),
        str(gc.GAIA_BASE / "vault"),
    ]
    hermes = gc.cfg("hermes_base")
    if hermes:
        h = str(hermes)
        srcs.append(h if h.endswith("memories") else os.path.join(h, "memories"))
    return srcs


SOURCES = _default_sources()


def collect_md_files():
    files = []
    for src in SOURCES:
        if not os.path.isdir(src):
            print(f"[warn] source absente: {src}")
            continue
        for root, _dirs, names in os.walk(src):
            for n in names:
                if n.lower().endswith(".md"):
                    files.append(os.path.join(root, n))
    return sorted(files)


def chunk_text(text):
    text = text.strip()
    step = CHUNK_SIZE - OVERLAP
    return [text[i:i + CHUNK_SIZE] for i in range(0, len(text), step)
            if text[i:i + CHUNK_SIZE].strip()]


def embed(text: str) -> list[float]:
    body = _json.dumps({"model": MODEL_NAME, "prompt": text}).encode()
    req = urllib.request.Request(OLLAMA_EMBED_URL, data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = _json.loads(resp.read())
    return data["embedding"]


def commit_notes_qwen(db, rows, table_name="notes_qwen"):
    """Remplace la table seulement si `rows` est non vide (évite perte d'index)."""
    if not rows:
        return False
    if table_name in db.table_names():
        db.drop_table(table_name)
    db.create_table(table_name, data=rows, mode="create")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retry", action="store_true")
    args = ap.parse_args()

    # sanity check : le modèle doit répondre sur le mini-PC
    try:
        dim_test = len(embed("test"))
    except Exception as e:
        msg = (f"[embeddings] modèle {MODEL_NAME} indisponible sur "
               f"{OLLAMA_EMBED_URL} : {e.__class__.__name__}: {e}")
        print(msg)
        if args.retry:
            import time
            print("[embeddings] nouvelle tentative dans 60s...")
            time.sleep(60)
            try:
                dim_test = len(embed("test"))
            except Exception as e2:
                print(f"[embeddings] échec après retry: {e2}")
                sys.exit(1)
        else:
            sys.exit(1)

    print(f"[embeddings] dimension Qwen3-Embedding: {dim_test} "
          f"(vs e5-small actuel: {E5_DIM}) — delta {dim_test - E5_DIM:+d}")

    rows = []
    files = collect_md_files()
    for path in files:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
        rel = os.path.basename(path)
        chunks = chunk_text(text)
        for j, ch in enumerate(chunks):
            emb = embed("passage: " + ch)
            rows.append({"source": rel, "path": path, "chunk": j,
                         "text": ch, "vector": emb})
        print(f"  indexé {rel}: {len(chunks)} chunks", flush=True)

    import lancedb
    db = lancedb.connect(DB_PATH)
    if not commit_notes_qwen(db, rows):
        print("[embeddings] corpus vide — table 'notes_qwen' conservée, abandon")
        sys.exit(1)
    print(f"[embeddings] OK — {len(rows)} chunks / {len(files)} fichiers "
          f"-> table 'notes_qwen' ({DB_PATH}), dim={dim_test}")


if __name__ == "__main__":
    main()
