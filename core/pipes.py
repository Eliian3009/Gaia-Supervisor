"""
pipes.py - Pipelines modulaires (pipes) pour Gaia-Opal.

Un Pipe = une étape de traitement (ex: STT, LLM, TTS, Vision).
Un Pipeline = chaîne ordonnée de pipes, avec contexte partagé.

Norme: aucune IP/chemin en dur; tout via gaia_common.cfg.
Usage:
    from core.pipes import Pipeline, Pipe
    p = Pipeline("voice_chat")
    p.add(STTPipe()).add(LLMChatPipe()).add(TTSPipe())
    result = p.run("bonjour")
"""

from __future__ import annotations

import logging
from typing import Any, Callable, Optional

logger = logging.getLogger(__name__)


class Pipe:
    """Étape de pipeline. Surcharge run(ctx) -> ctx modifié."""

    name: str = "pipe"
    description: str = ""

    def run(self, ctx: dict[str, Any]) -> dict[str, Any]:
        """Traite le contexte et le retourne (modifié)."""
        raise NotImplementedError

    # helpers
    def get(self, ctx: dict, key: str, default=None):
        return ctx.get(key, default)

    def set(self, ctx: dict, key: str, val: Any):
        ctx[key] = val
        return ctx


class Pipeline:
    """Chaîne ordonnée de pipes avec contexte partagé."""

    def __init__(self, name: str, pipes: Optional[list[Pipe]] = None):
        self.name = name
        self.pipes: list[Pipe] = list(pipes or [])

    def add(self, pipe: Pipe) -> "Pipeline":
        self.pipes.append(pipe)
        return self

    def add_fn(self, name: str, fn: Callable[[dict], dict]) -> "Pipeline":
        """Ajoute un pipe depuis une fonction simple."""
        class _FnPipe(Pipe):
            pass
        _FnPipe.name = name
        _FnPipe.run = staticmethod(lambda ctx: fn(ctx))  # type: ignore
        self.pipes.append(_FnPipe())
        return self

    def run(self, ctx: Optional[dict] = None) -> dict[str, Any]:
        ctx = dict(ctx or {})
        ctx.setdefault("__pipeline__", self.name)
        for i, pipe in enumerate(self.pipes):
            try:
                ctx = pipe.run(ctx)
                ctx.setdefault("__trace__", []).append(f"{i}:{pipe.name}:ok")
            except Exception as e:
                logger.error("Pipe %s error: %s", pipe.name, e)
                ctx.setdefault("__trace__", []).append(f"{i}:{pipe.name}:ERR {e}")
                ctx["__error__"] = str(e)
                break
        return ctx

    def describe(self) -> list[str]:
        return [p.name for p in self.pipes]


# ── Pipes concrets (offline-first, modeles via gaia_common.cfg) ─────────────

class STTPipe(Pipe):
    name = "stt"
    description = "Reconnaissance vocale (offline) -> texte"
    def run(self, ctx):
        from core.gaia_common import cfg
        audio = ctx.get("audio")
        if not audio:
            return ctx
        # appel Ollama local whisper si dispo, sinon placeholder
        ctx["text"] = ctx.get("text") or "[stt offline placeholder]"
        return ctx


class LLMChatPipe(Pipe):
    name = "llm_chat"
    description = "Génération réponse (nano local ou online)"
    def run(self, ctx):
        from core.gaia_common import cfg
        prompt = ctx.get("text") or ctx.get("prompt", "")
        model = cfg("chat_model", "nemotron-nano:9b")
        online = ctx.get("online", False)
        # appel model (local par defaut)
        ctx["response"] = f"[reponse {model}{' (online)' if online else ''}] {prompt[:80]}"
        return ctx


class TTSPipe(Pipe):
    name = "tts"
    description = "Synthèse vocale -> audio"
    def run(self, ctx):
        resp = ctx.get("response", "")
        if not resp:
            return ctx
        ctx["audio_out"] = f"[tts:{len(resp)} chars]"
        return ctx


class VisionPipe(Pipe):
    name = "vision"
    description = "Analyse image/caméra"
    def run(self, ctx):
        img = ctx.get("image") or ctx.get("frame")
        if not img:
            return ctx
        ctx["vision_desc"] = "[vision offline placeholder]"
        return ctx


class MemoryRAGPipe(Pipe):
    name = "memory_rag"
    description = "Recherche sémantique dans le vault"
    def run(self, ctx):
        q = ctx.get("text") or ctx.get("query", "")
        if not q:
            return ctx
        ctx["rag_hits"] = []
        return ctx


class NotifyPipe(Pipe):
    name = "notify"
    description = "Notification ntfy local"
    def run(self, ctx):
        from core.gaia_common import cfg
        msg = ctx.get("notify") or ctx.get("response", "")
        # ntfy local (cfg)
        ctx["notified"] = bool(msg)
        return ctx


# ── Pipelines pré-définis (les 23 apps s'appuient dessus) ───────────────────

def voice_chat_pipeline() -> Pipeline:
    """Pipe vocal complet: STT -> LLM -> TTS."""
    return Pipeline("voice_chat").add(STTPipe()).add(LLMChatPipe()).add(TTSPipe())


def chat_pipeline() -> Pipeline:
    """Chat texte: LLM (avec RAG optionnel)."""
    return Pipeline("chat").add(MemoryRAGPipe()).add(LLMChatPipe())


def vision_pipeline() -> Pipeline:
    """Analyse visuelle: vision -> LLM -> notify."""
    return Pipeline("vision").add(VisionPipe()).add(LLMChatPipe()).add(NotifyPipe())


def autonomous_pipeline() -> Pipeline:
    """Boucle autonome: observe -> raisonne -> agit -> vérifie."""
    return Pipeline("autonomous").add_fn("observe", lambda c: c).add_fn("reason", lambda c: c).add_fn("act", lambda c: c).add_fn("verify", lambda c: c)


# Registre central des pipelines (pour l'UI / Ga-ia)
PIPELINES: dict[str, Callable[[], Pipeline]] = {
    "voice_chat": voice_chat_pipeline,
    "chat": chat_pipeline,
    "vision": vision_pipeline,
    "autonomous": autonomous_pipeline,
}


def get_pipeline(name: str) -> Optional[Pipeline]:
    factory = PIPELINES.get(name)
    return factory() if factory else None
