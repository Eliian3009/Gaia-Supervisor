"""crawl4ai_store.py - Crawl → stockage local docs/RAG (Maj1).

Trust=0 : contenu stocké sous GAIA_BASE/docs/crawl uniquement.
Pas d'exfiltration. Si crawl4ai absent, accepte ingest manuel de texte.
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from urllib.parse import urlparse

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    from core import gaia_common as gc

CRAWL_DIR = Path(gc.GAIA_BASE) / "docs" / "crawl"
INDEX_FILE = CRAWL_DIR / "index.json"


def info() -> dict:
    """Métadonnées crawl4ai_store (injection Maj1)."""
    try:
        import crawl4ai  # noqa: F401
        available = True
        dep = "crawl4ai"
    except Exception:
        available = False
        dep = "crawl4ai (missing)"
    return gc.ok(
        module="crawl4ai_store",
        offline=True,
        dep=dep,
        available=available,
        store=str(CRAWL_DIR),
        description="Ingest crawl/texte vers docs locaux (pas d'exfil)",
    )


def status() -> dict:
    """État du store crawl local."""
    CRAWL_DIR.mkdir(parents=True, exist_ok=True)
    data = _load()
    meta = info()
    return gc.ok(
        available=bool(meta.get("available")),
        entries=len(data.get("items", [])),
        path=str(INDEX_FILE),
    )


def _load() -> dict:
    if not INDEX_FILE.exists():
        return {"items": []}
    try:
        return json.loads(INDEX_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"items": []}


def _save(data: dict) -> None:
    CRAWL_DIR.mkdir(parents=True, exist_ok=True)
    INDEX_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def ingest_text(source: str, text: str, title: str = "") -> dict:
    """Stocke un document texte localement (ingest manuel / résultat crawl)."""
    if not text:
        return gc.err("text requis", code="invalid_args")
    source = source or "manual"
    safe = "".join(c if c.isalnum() or c in "-_." else "_" for c in source)[:80] or "doc"
    ts = int(time.time())
    fname = f"{safe}_{ts}.md"
    path = CRAWL_DIR / fname
    CRAWL_DIR.mkdir(parents=True, exist_ok=True)
    header = f"# {title or source}\n\nsource: {source}\n\n"
    path.write_text(header + text, encoding="utf-8")
    data = _load()
    item = {
        "source": source,
        "title": title or source,
        "path": str(path),
        "bytes": path.stat().st_size,
        "ts": ts,
    }
    data.setdefault("items", []).append(item)
    _save(data)
    try:
        import vector_store as vs
        vs.upsert(f"crawl:{safe}:{ts}", text[:4000], meta=item)
    except Exception:
        pass
    return gc.ok(**item)


def fetch_and_store(url: str) -> dict:
    """Tente un fetch local. Refuse les schémas non http(s)."""
    if not url:
        return gc.err("url requise", code="invalid_args")
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return gc.err("schema non autorise", code="invalid_url")
    try:
        import urllib.request
        req = urllib.request.Request(url, headers={"User-Agent": "Gaia-CrawlLocal/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read(500_000)
        text = raw.decode("utf-8", errors="replace")
        return ingest_text(url, text, title=parsed.netloc or url)
    except Exception as e:
        return gc.err(str(e)[:160], code="crawl_error")


def list_docs() -> dict:
    """Liste les documents crawl stockés localement."""
    data = _load()
    return gc.ok(items=data.get("items", []), count=len(data.get("items", [])))
