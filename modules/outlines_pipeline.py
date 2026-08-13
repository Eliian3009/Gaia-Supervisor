"""
outlines_pipeline.py - Génération structurée via Outlines (100% local, Ollama).

Outlines contraint la sortie du LLM (grammaire / JSON schema / regex) — idéal
pour produire du JSON strict depuis Ollama sans parsing fragile. Backend Ollama
local (cfg("ollama_base")), aucun appel cloud.

⚠️ Prérequis (une fois, avec réseau) :
    pip install outlines
Le runtime reste LOCAL : Outlines pointe sur Ollama (http://127.0.0.1:11434).

Fallback : si outlines absent, on retombe sur gaia_common.ollama_chat + parse
JSON tolérant (pas de crash à l'import ni à l'appel).

Conforme NORME : aucun chemin/IP en dur (via gaia_common.cfg).
"""

import json
from typing import Optional

try:
    from gaia_common import cfg, ollama_chat, parse_json
except Exception:
    def cfg(key, default=None):
        return default
    def ollama_chat(*a, **k):
        return ""
    def parse_json(t):
        try:
            return json.loads(t)
        except Exception:
            return {}


class OutlinesUnavailable(Exception):
    pass


_model_cache = {}


def _get_model(model: Optional[str] = None):
    """Retourne un modèle Outlines (Ollama local). Lazy + singleton."""
    global _model_cache
    mdl = model or cfg("chat_model", "nemotron-nano:9b")
    if mdl in _model_cache:
        return _model_cache[mdl]
    try:
        import outlines
    except ImportError:
        raise OutlinesUnavailable("outlines non installe -> pip install outlines")
    base = cfg("ollama_base", "http://127.0.0.1:11434")
    # Outlines >= 0.2 : backend ollama
    model_obj = outlines.models.ollama(mdl, base_url=base)
    _model_cache[mdl] = model_obj
    return model_obj


def structured_generate(prompt: str, schema: dict, model: Optional[str] = None):
    """Génère un objet JSON strictement conforme au `schema` (Outlines).

    schema : dict JSON-schema (ex: {"name": str, "age": int}).
    Retourne le dict parsé (ou {} en fallback).
    """
    try:
        import outlines
        mdl = _get_model(model)
        generator = outlines.generate.json(mdl, schema)
        raw = generator(prompt)
        # Outlines retourne souvent un objet déjà typé -> on le sérialise
        if isinstance(raw, (dict, list)):
            return raw
        return json.loads(raw) if isinstance(raw, str) else raw
    except OutlinesUnavailable:
        # fallback : ollama_chat + parse tolérant
        out = ollama_chat([{"role": "user", "content": prompt}],
                          model=model or cfg("chat_model"),
                          format="json")
        return parse_json(out)
    except Exception as e:
        return {"_error": str(e)}


def choice_generate(prompt: str, choices: list, model: Optional[str] = None):
    """Force la sortie à l'une des `choices` (classification contrainte)."""
    try:
        import outlines
        mdl = _get_model(model)
        generator = outlines.generate.choice(mdl, choices)
        return generator(prompt)
    except OutlinesUnavailable:
        out = ollama_chat([{"role": "user", "content": prompt}],
                          model=model or cfg("chat_model"))
        # heuristique : première choice présente dans la réponse
        for c in choices:
            if c.lower() in out.lower():
                return c
        return choices[0]
    except Exception as e:
        return {"_error": str(e)}


# Exemple de schéma pour le router Gaia-OS (intention -> action)
ROUTER_SCHEMA = {
    "type": "object",
    "properties": {
        "intent": {"type": "string"},
        "app": {"type": "string", "enum": [
            "agenda", "dreams", "files", "github", "health", "home",
            "mail", "network", "studio3d", "terminal", "vision",
        ]},
        "action": {"type": "string"},
    },
    "required": ["intent", "app", "action"],
}


def route_nl(text: str, model: Optional[str] = None) -> dict:
    """Route du langage naturel vers une app Gaia (structuré via Outlines)."""
    prompt = f"Analyse la demande et réponds au schéma. Demande: {text}"
    return structured_generate(prompt, ROUTER_SCHEMA, model=model)


if __name__ == "__main__":
    print(route_nl("montre moi ma prochaine reunion"))
