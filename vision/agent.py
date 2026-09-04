# -*- coding: utf-8 -*-
"""vision/agent.py — service gaia.vision.request sur le bus NATS.

Payload JSON : {"image_path": "...", "prompt": "...", "action_mode": "describe"|"tools"}
 - describe -> Qwen2.5-VL décrit l'image.
 - tools    -> ajoute un system prompt imposant une réponse JSON d'actions
               {"actions":[{"type":"click","coords":[x,y]},...]}.

Backend : Ollama sur le PC Puissance (http://10.0.0.1:11434/api/chat),
modèle hf.co/unsloth/Qwen2.5-VL-7B-Instruct-GGUF:Q4_K_M (image en base64).
"""
import base64
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bus.client import GaiaBus  # noqa: E402

import json as _json
import urllib.request  # noqa: E402

OLLAMA_URL = os.environ.get("GAIA_OLLAMA_VISION_URL",
                            "http://10.0.0.1:11434/api/chat")
MODEL = os.environ.get("GAIA_VISION_MODEL",
                       "hf.co/unsloth/Qwen2.5-VL-7B-Instruct-GGUF:Q4_K_M")

TOOLS_SYSTEM_PROMPT = (
    "Tu es un agent vision qui contrôle un écran. Analyse l'image et réponds "
    "UNIQUEMENT avec du JSON valide, sans texte autour, au format exact :\n"
    '{"actions": [{"type": "click", "coords": [x, y]}]}\n'
    'Types d\'action possibles : "click", "double_click", "type", "scroll". '
    "Les coordonnées sont en pixels dans l'image fournie."
)


def encode_image_b64(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


def handle_vision_request(subject: str, payload) -> dict:
    try:
        image_path = payload["image_path"]
        prompt = payload.get("prompt", "")
        action_mode = payload.get("action_mode", "describe")
        b64 = encode_image_b64(image_path)
    except Exception as e:
        return {"ok": False, "error": f"payload invalide: {e}"}

    messages = []
    if action_mode == "tools":
        messages.append({"role": "system", "content": TOOLS_SYSTEM_PROMPT})
    messages.append({
        "role": "user",
        "content": prompt,
        "images": [b64],
    })

    body = _json.dumps({"model": MODEL, "messages": messages,
                        "stream": False}).encode()
    req = urllib.request.Request(
        OLLAMA_URL, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            data = _json.loads(resp.read())
    except Exception as e:
        return {"ok": False, "error": f"ollama indisponible ({OLLAMA_URL}): {e}"}

    content = data.get("message", {}).get("content", "")
    out = {
        "ok": True,
        "action_mode": action_mode,
        "model": MODEL,
        "response": content,
    }
    if action_mode == "tools":
        # extraction tolérante du bloc JSON
        actions = None
        for candidate in (content,
                           content[content.find("{"):content.rfind("}") + 1]):
            try:
                parsed = json.loads(candidate)
                if isinstance(parsed, dict) and "actions" in parsed:
                    actions = parsed["actions"]
                    break
            except Exception:
                continue
        if actions is None:
            out["ok"] = False
            out["error"] = "réponse non-JSON du modèle"
            out["raw"] = content
        else:
            out["actions"] = actions
    return out


def main():
    import asyncio

    async def _run():
        bus = GaiaBus()
        await bus.connect()
        print(f"[vision-agent] prêt — souscrit gaia.vision.request "
              f"(backend {MODEL} @ {OLLAMA_URL})", flush=True)

        def handler(subject, payload):
            print(f"[vision-agent] requête reçue: {payload}", flush=True)
            result = handle_vision_request(subject, payload)
            print(f"[vision-agent] réponse: {_json.dumps(result)[:400]}", flush=True)
            return result

        await bus.subscribe("gaia.vision.request", handler, queue="gaia-vision")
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
