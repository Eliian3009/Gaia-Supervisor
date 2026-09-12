"""Centre d'intelligence Gaia — façade unifiée savoir + documents.

Fusionne :
- souvenirs légers (memory_store.remember/recall)
- RAG vault personnel (memory_store.query)
- RAG documents projet (rag_docs.docs_query/index_docs)

100 % offline · Trust=0 pour les écritures sensibles.
"""
from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

import gaia_common as gc


def _safe_import(name: str, attr: str):
    try:
        mod = __import__(name, fromlist=[attr])
        return getattr(mod, attr)
    except Exception:
        return None


def status() -> dict[str, Any]:
    """État global du centre d'intelligence."""
    out: dict[str, Any] = {
        "ok": True,
        "docs_dir": str(gc.path("docs")),
        "vault_dir": str((gc.path("memory").parent / "memory_vault").resolve()),
        "ingest_dir": str(gc.path("knowledge_ingest")),
        "facts": 0,
        "docs_indexed": 0,
        "vault_chunks": 0,
        "ingest_files": 0,
    }
    try:
        from core import memory_store as ms

        items = ms._load_mem() if hasattr(ms, "_load_mem") else []
        out["facts"] = len(items)
    except Exception:
        pass
    try:
        from modules import rag_docs

        info = rag_docs.index_info()
        out["docs_indexed"] = int(info.get("chunks") or info.get("count") or 0)
        out["docs_mode"] = info.get("mode", "?")
    except Exception:
        pass
    try:
        from core import memory_store as ms

        vi = ms.index_info()
        out["vault_chunks"] = int(vi.get("chunks") or 0)
    except Exception:
        pass
    ingest = Path(out["ingest_dir"])
    if ingest.is_dir():
        out["ingest_files"] = sum(1 for p in ingest.rglob("*") if p.is_file())
    return out


def remember_fact(text: str, category: str = "note", sujet: str | None = None) -> dict[str, Any]:
    """Ajoute un fait au savoir Gaia (mémoire légère)."""
    text = (text or "").strip()
    if not text:
        return {"ok": False, "error": "texte vide"}
    try:
        from core import memory_store as ms

        item = ms.remember(text, category=category, sujet=sujet)
        if item:
            return {"ok": True, "item": item, "message": f"Mémorisé : «{text[:80]}»"}
        return {"ok": False, "error": "remember a échoué"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def add_knowledge(
    text: str,
    *,
    title: str = "",
    category: str = "knowledge",
    also_remember: bool = True,
) -> dict[str, Any]:
    """Ajoute du texte au savoir : fichier chunkable + souvenir optionnel."""
    text = (text or "").strip()
    if not text:
        return {"ok": False, "error": "texte vide"}
    ingest = Path(gc.path("knowledge_ingest"))
    ingest.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^\w\-]+", "-", (title or text[:40]).lower()).strip("-")[:48] or "note"
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    path = ingest / f"{stamp}-{slug}.md"
    header = f"# {title or slug}\n\n" if title else ""
    body = f"{header}{text}\n"
    path.write_text(body, encoding="utf-8")
    remembered = None
    if also_remember:
        remembered = remember_fact(text[:500], category=category)
    return {
        "ok": True,
        "path": str(path),
        "bytes": len(body.encode("utf-8")),
        "remembered": remembered.get("ok") if isinstance(remembered, dict) else False,
        "message": f"Ajouté au savoir ({path.name}).",
    }


def chunk_and_index(*, include_vault: bool = True, include_docs: bool = True) -> dict[str, Any]:
    """Indexe / ré-indexe toutes les sources de connaissance."""
    results: dict[str, Any] = {"ok": True, "steps": []}
    if include_docs:
        try:
            from modules import rag_docs

            r = rag_docs.index_docs()
            results["steps"].append({"source": "docs", "result": r})
        except Exception as e:
            results["steps"].append({"source": "docs", "error": str(e)})
            results["ok"] = False
    if include_vault:
        try:
            from core import memory_store as ms

            r = ms.index_vault()
            results["steps"].append({"source": "vault", "result": r})
        except Exception as e:
            results["steps"].append({"source": "vault", "error": str(e)})
    ingest = Path(gc.path("knowledge_ingest"))
    if ingest.is_dir() and any(ingest.rglob("*.md")):
        docs = Path(gc.path("docs"))
        docs.mkdir(parents=True, exist_ok=True)
        copied = 0
        for src in ingest.rglob("*.md"):
            dest = docs / "knowledge" / src.name
            dest.parent.mkdir(parents=True, exist_ok=True)
            if not dest.exists() or dest.stat().st_mtime < src.stat().st_mtime:
                dest.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
                copied += 1
        results["steps"].append({"source": "ingest_sync", "copied": copied})
        if copied and include_docs:
            try:
                from modules import rag_docs

                r = rag_docs.index_docs()
                results["steps"].append({"source": "docs_reindex", "result": r})
            except Exception as e:
                results["steps"].append({"source": "docs_reindex", "error": str(e)})
    n_steps = len(results["steps"])
    results["message"] = f"Indexation terminée ({n_steps} étape(s))."
    return results


def search_all(query: str, top_k: int = 6, who: str | None = None) -> dict[str, Any]:
    """Recherche unifiée : faits + vault + documents."""
    q = (query or "").strip()
    if not q:
        return {"ok": False, "error": "requête vide", "hits": []}
    hits: list[dict[str, Any]] = []

    try:
        from core import memory_store as ms

        for item in ms.recall(q, top_k=top_k) or []:
            hits.append({
                "source": "memory",
                "score": float(item.get("weight", 1)),
                "text": item.get("text", ""),
                "category": item.get("category", ""),
                "id": item.get("id"),
            })
    except Exception:
        pass

    try:
        from core import memory_store as ms

        vres = ms.query(q, who=who, top_k=top_k)
        for h in vres if isinstance(vres, list) else (vres.get("hits") or []):
            if isinstance(h, dict):
                hits.append({
                    "source": "vault",
                    "score": float(h.get("score", h.get("similarity", 0.5))),
                    "text": h.get("text", h.get("chunk", "")),
                    "file": h.get("source", h.get("file", "")),
                })
    except Exception:
        pass

    try:
        from modules import rag_docs

        dres = rag_docs.docs_query(q, top_k=top_k)
        for h in dres if isinstance(dres, list) else (dres.get("results") or dres.get("hits") or []):
            if isinstance(h, dict):
                hits.append({
                    "source": "docs",
                    "score": float(h.get("score", 0.5)),
                    "text": h.get("text", h.get("chunk", "")),
                    "file": h.get("source", h.get("src", "")),
                })
    except Exception:
        pass

    try:
        from modules.gaia_ffi import is_crate_available, knowledge_search

        if is_crate_available("knowledge"):
            rust = knowledge_search(q, root=str(gc.path("docs")))
            for h in rust.get("hits") or []:
                if isinstance(h, dict):
                    hits.append({
                        "source": "rust",
                        "score": float(h.get("rank", 0.5)),
                        "text": h.get("snippet", ""),
                        "file": h.get("relative_path", h.get("file_name", "")),
                    })
    except Exception:
        pass

    hits.sort(key=lambda x: x.get("score", 0), reverse=True)
    hits = hits[:top_k]
    return {"ok": True, "query": q, "count": len(hits), "hits": hits}


def format_hits_for_chat(result: dict[str, Any], max_chars: int = 1200) -> str:
    """Formate les résultats pour affichage chat."""
    if not result.get("ok"):
        return f"Recherche : {result.get('error', 'échec')}"
    hits = result.get("hits") or []
    if not hits:
        return "Aucun résultat dans le savoir Gaia pour cette question."
    lines = [f"**Savoir Gaia** — {len(hits)} résultat(s) pour «{result.get('query', '')}» :\n"]
    for i, h in enumerate(hits[:5], 1):
        src = h.get("source", "?")
        txt = (h.get("text") or "")[:220].replace("\n", " ")
        file = h.get("file", "")
        suffix = f" · `{file}`" if file else ""
        lines.append(f"{i}. [{src}]{suffix} — {txt}")
    text = "\n".join(lines)
    return text[:max_chars]


def context_for_llm(query: str, top_k: int = 4) -> str:
    """Extrait un bloc contexte pour injection LLM."""
    res = search_all(query, top_k=top_k)
    if not res.get("hits"):
        return ""
    parts = ["Contexte savoir Gaia :"]
    for h in res["hits"]:
        parts.append(f"- ({h.get('source')}) {(h.get('text') or '')[:300]}")
    return "\n".join(parts)[:2000]


def list_recent_facts(limit: int = 12) -> list[dict[str, Any]]:
    """Derniers faits mémorisés."""
    try:
        from core import memory_store as ms

        items = ms._load_mem() if hasattr(ms, "_load_mem") else []
        return list(reversed(items[-limit:]))
    except Exception:
        return []
