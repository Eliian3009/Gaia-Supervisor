#!/usr/bin/env python3
"""edge/llm_streamer.py — Stream LLM chunks V1800 (qwen→Edge LLM)."""
import os, sys, time, json, logging, threading
import urllib.request, urllib.error
log = logging.getLogger("edge.llm_streamer")
OLLAMA_URL = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
EDGE_URL = "http://127.0.0.1:11435/chat"
FALLBACK_CACHE = os.environ.get("GAIA_LLM_CACHE", "")


class LLMStreamClient:
    """Client LLM streaming — qwen:14b → Edge LLM :11435.

    Trust=0 — local uniquement.
    """

    def __init__(self, model: str = "qwen2.5:14b-instruct-q4_K_M") -> None:
        self.model = model
        self._cache = FALLBACK_CACHE if FALLBACK_CACHE and os.path.exists(FALLBACK_CACHE) else None

    def _stream_ollama(self, prompt: str) -> str:
        """Stream tokens depuis Ollama (SSE)."""
        try:
            req = urllib.request.Request(
                f"{OLLAMA_URL}/api/chat",
                data=json.dumps({"model": self.model, "messages": [{"role":"user","content":prompt}], "stream":True}).encode(),
                headers={"Content-Type":"application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=60, encoding="utf-8") as resp:
                for line in resp:
                    line = line.decode("utf-8",errors="replace").strip()
                    if not line: continue
                    chunk = json.loads(line)
                    msg = chunk.get("message",{})
                    if "content" in msg:
                        yield msg["content"]
        except Exception as exc:
            log.debug(f"[V1800] Ollama stream: {exc}")

    def _cache_fallback(self, prompt: str) -> str:
        """Fallback cache local Q4_K_M si Ollama down."""
        if self._cache and os.path.exists(self._cache):
            try:
                with open(self._cache, "r", encoding="utf-8", errors="replace") as f:
                    return f.read()[:500]  # snippet cached
            except Exception: pass
        return "LLM offline — fallback cache empty"

    def stream(self, prompt: str):
        """Yield chunk tokens — from Ollama ou fallback cache."""
        had_data = False
        for token in self._stream_ollama(prompt):
            had_data = True
            yield token
        if not had_data:
            log.warning("[V1800] Ollama unavailable — cache fallback")
            yield self._cache_fallback(prompt)

    def get_or_emit_bus(self, prompt: str) -> None:
        """Stream vers EventBus : llm.stream.chunk (token) + llm.stream.done."""
        try:
            from kernel.eventbus import get_bus
            bus = get_bus()
        except Exception:
            bus = None
        full = ""
        if bus:
            bus.emit("llm.stream.start", {"model":self.model,"prompt":prompt[:50]})
        for token in self.stream(prompt):
            full += token
            if bus:
                bus.emit("llm.stream.chunk", {"token":token, "partial":full})
            else:
                sys.stdout.write(token); sys.stdout.flush()
        if bus:
            bus.emit("llm.stream.done", {"full":full,"model":self.model})
        return full


def main() -> int:
    prompt = sys.argv[1] if len(sys.argv)>1 else "Décris la chaîne Gaia-Opal en 2 phrases"
    client = LLMStreamClient()
    print(f"[V1800] Streaming {client.model} → Edge LLM :11435...")
    full = client.get_or_emit_bus(prompt)
    print(f"\n[V1800] done (cache={os.path.exists(FALLBACK_CACHE) if FALLBACK_CACHE else False})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
