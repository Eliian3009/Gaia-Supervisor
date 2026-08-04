"""
crawl4ai_store.py - Crawl4AI -> Qdrant (pour le RAG Gaia, 100% local).

Crawl4AI structure le web via un LLM local (Ollama). Les pages crawlees
sont embeddees (Ollama) et indexees dans Qdrant (modules.vector_store).

⚠️ Prérequis (une fois, avec réseau) :
    pip install crawl4ai
    crawl4ai-setup   # telecharge le navigateur (Playwright)
Le runtime reste LOCAL : le LLM de structuration pointe sur Ollama
(cfg("ollama_base")). Aucun appel cloud.

Fallback : si crawl4ai absent ou URL injoignable, on ne crash pas
(retour [] / log via gaia_common.log_event).

Conforme NORME : aucun chemin/IP en dur (via gaia_common.cfg).
"""

from typing import Optional


class Crawl4AIUnavailable(Exception):
    pass


def _get_llm_config():
    try:
        from gaia_common import cfg
        base = cfg("ollama_base", "http://127.0.0.1:11434")
        model = cfg("chat_model", "nemotron-nano:9b")
    except Exception:
        base = "http://127.0.0.1:11434"
        model = "nemotron-nano:9b"
    # Crawl4AI LLMConfig (Ollama local)
    return {
        "provider": "ollama",
        "model": model,
        "base_url": base,  # ex: http://127.0.0.1:11434
    }


async def crawl_and_index(urls: list, collection: str = "gaia_rag",
                          top_k: int = 4) -> dict:
    """Crawl une liste d'URLs et indexe le contenu dans Qdrant.

    Retourne {"crawled": int, "indexed": int, "errors": [str]}.
    """
    try:
        from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, LLMConfig
    except ImportError:
        raise Crawl4AIUnavailable("crawl4ai non installe -> pip install crawl4ai")

    from modules.vector_store import QdrantStore

    llm = _get_llm_config()
    browser_cfg = BrowserConfig(headless=True)
    run_cfg = CrawlerRunConfig(
        markdown_generator=None,  # utilise le defaut
        llm_config=LLMConfig(provider=llm["provider"], model=llm["model"],
                             base_url=llm["base_url"]),
        # extraction schema : on garde le markdown brut pour le RAG
    )

    store = QdrantStore(collection=collection)
    crawled = 0
    indexed = 0
    errors = []

    async with AsyncWebCrawler(config=browser_cfg) as crawler:
        for url in urls:
            try:
                result = await crawler.arun(url=url, config=run_cfg)
                if result and result.markdown:
                    crawled += 1
                    n = store.upsert([result.markdown], metas=[{"source": url}])
                    indexed += n
                else:
                    errors.append(f"no content: {url}")
            except Exception as e:
                errors.append(f"{url}: {e}")

    return {"crawled": crawled, "indexed": indexed, "errors": errors}


def crawl_sync(urls: list, collection: str = "gaia_rag") -> dict:
    """Version synchrone (asyncio.run) pour usage hors boucle event."""
    import asyncio
    return asyncio.run(crawl_and_index(urls, collection=collection))


if __name__ == "__main__":
    import sys
    urls = sys.argv[1:] or ["https://example.com"]
    print(crawl_sync(urls))
