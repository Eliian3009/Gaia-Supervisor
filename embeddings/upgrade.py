# -*- coding: utf-8 -*-
"""embeddings/upgrade.py — ré-indexe le corpus RAG avec Qwen3-Embedding-0.6B GGUF.

Remplace l'indexation e5-small (rag/index.py de gaia-stack, table 'notes') par
des embeddings hf.co/Qwen/Qwen3-Embedding-0.6B-GGUF via l'API Ollama
/api/embeddings du mini-PC (http://10.0.0.2:11434). Stocke dans une nouvelle
table LanceDB 'notes_qwen' (l'ancienne table 'notes' n'est pas touchée).

Usage : python embeddings/upgrade.py [--retry]
"""
import argparse
import os
import sys
import urllib.request
import json as _json
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "core"))

from gaia_common import cfg, GAIA_BASE

# Config from gaia.json or env override
OLLAMA_EMBED_URL = os.environ.get("GAIA_OLLAMA_EMBED_URL",
                                  cfg("ollama_base", "http://127.0.0.1:11434") + "/api/embeddings")
MODEL_NAME = os.environ.get("GAIA_EMBED_MODEL",
                            "hf.co/Qwen/Qwen3-Embedding-0.6B-GGUF:Q8_0")

# RAG storage location from config, fallback to gaia-stack in GAIA_BASE parent
GAIA_STACK_BASE = os.environ.get("GAIA_STACK_BASE",
                                 str(Path(GAIA_BASE).parent / "gaia-stack"))
BASE = os.path.join(GAIA_STACK_BASE, "rag")
DB_PATH = os.path.join(BASE, "db")

E5_DIM = 384  # intfloat/multilingual-e5-small

# Sources: use config if available, else default to gaia-stack locations
SOURCES = os.environ.get("GAIA_EMBED_SOURCES", "").split(";") if os.environ.get("GAIA_EMBED_SOURCES") else [
    os.path.join(GAIA_STACK_BASE, "memories"),
    os.path.join(str(Path.home()), "Documents", "Obsidian Vault"),
]
CHUNK_SIZE = 500
OVERLAP = 50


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

    if not rows:
        print("[embeddings] ❌ ERREUR: aucun chunk collecté — sources manquantes ou vides")
        print(f"   Sources configurées: {SOURCES}")
        sys.exit(1)

    import lancedb
    db = lancedb.connect(DB_PATH)
    
    # Drop old table ONLY if we have valid rows to replace it
    if "notes_qwen" in db.table_names():
        db.drop_table("notes_qwen")
    
    tbl = db.create_table("notes_qwen", data=rows, mode="create")
    print(f"[embeddings] OK — {len(rows)} chunks / {len(files)} fichiers "
          f"-> table 'notes_qwen' ({DB_PATH}), dim={dim_test}")


if __name__ == "__main__":
    main()
