# -*- coding: utf-8 -*-
"""router/route.py — routeur à règles sur gaia.route (pas de LLM pour l'instant).

Payload JSON : {"intent_text": "...", ...}
Classification par mots-clés FR, puis republication sur :
  vision -> gaia.vision.request | voice -> gaia.voice.asr
  coder  -> gaia.coder.request  | llm   -> gaia.llm.request
Réponse JSON : {"target_subject": ..., "intent": ...}.

NOTE: This router uses publish (fire-and-forget), not request/reply.
If the original message has msg.reply set, it will be forwarded by the
underlying handler. Handlers should use request() on downstream services
if they need responses.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from bus.client import GaiaBus  # noqa: E402

RULES = [
    ("vision", ("image", "vision", "photo", "capture", "ecran", "écran", "vois")),
    ("voice", ("audio", "vocal", "voix", "micro", "dicte")),
    ("coder", ("code", "coder", "fonction", "bug", "refactor", "script")),
]
DEFAULT_INTENT = "llm"
TARGETS = {
    "vision": "gaia.vision.request",
    "voice": "gaia.voice.asr",
    "coder": "gaia.coder.request",
    "llm": "gaia.llm.request",
}


def classify(text: str) -> str:
    t = text.lower()
    for intent, keywords in RULES:
        if any(k in t for k in keywords):
            return intent
    return DEFAULT_INTENT


def main():
    import asyncio

    async def _run():
        bus = GaiaBus()
        await bus.connect()
        print("[router] prêt — souscrit gaia.route", flush=True)

        async def handler(subject: str, payload) -> dict:
            intent = classify(payload.get("intent_text", "") if isinstance(payload, dict) else str(payload))
            target = TARGETS[intent]
            await bus.publish(target, payload)
            print(f"[router] {payload!r:.80} -> {target}", flush=True)
            return {"target_subject": target, "intent": intent}

        await bus.subscribe("gaia.route", handler)
        try:
            while True:
                await asyncio.sleep(1)
        except asyncio.CancelledError:
            pass
        finally:
            await bus.close()

    try:
        asyncio.run(_run())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
