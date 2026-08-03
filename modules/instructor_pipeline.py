"""
instructor_pipeline.py - Structured outputs via Instructor (100% local, Ollama).

Instructor ajoute le structured output / function-calling par-dessus un LLM
(ici LiteLLM -> Ollama local). Idéal pour extraire des objets typés (Pydantic)
depuis le langage naturel, sans parser du JSON à la main.

⚠️ Prérequis (une fois, avec réseau) :
    pip install instructor litellm
Le runtime reste LOCAL : LiteLLM pointe sur Ollama (cfg ollama_base).

Fallback : si instructor/litellm absent, on retombe sur gaia_common.ollama_chat
+ parse JSON tolérant (pas de crash à l'import ni à l'appel).

Conforme NORME : aucun chemin/IP en dur (via gaia_common.cfg).
"""

from typing import Optional, Type, TypeVar
import json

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


class InstructorUnavailable(Exception):
    pass


T = TypeVar("T")


def _api_base() -> str:
    return cfg("ollama_base", "http://127.0.0.1:11434")


def _resolve_model(model: Optional[str] = None) -> str:
    mdl = model or cfg("chat_model", "nemotron-nano:9b")
    if not mdl.startswith("ollama/"):
        mdl = f"ollama/{mdl}"
    return mdl


def extract(prompt: str, schema: Type[T], model: Optional[str] = None) -> T:
    """Extrait un objet typé (Pydantic/dataclass) depuis `prompt` via Instructor.

    schema : classe Pydantic ou dataclass décrivant la sortie attendue.
    Retourne une instance de `schema` (ou un dict fallback si libs absentes).
    """
    try:
        import instructor
        import litellm
        client = instructor.from_litellm(litellm.completion)
        resp = client.chat.completions.create(
            model=_resolve_model(model),
            messages=[{"role": "user", "content": prompt}],
            api_base=_api_base(),
            response_model=schema,
        )
        return resp
    except (ImportError, InstructorUnavailable):
        # fallback : ollama_chat + parse vers dict, puis on tente de peupler le schema
        out = ollama_chat([{"role": "user", "content": prompt}],
                          model=model or cfg("chat_model"), format="json")
        data = parse_json(out)
        try:
            return schema(**data) if hasattr(schema, "__pydantic_validator__") else schema(**data)
        except Exception:
            return data
    except Exception as e:
        return {"_error": str(e)}


def patch_litellm():
    """Patche litellm.global_httpx_client pour activer Instructor globalement."""
    try:
        import instructor
        import litellm
        return instructor.patch(litellm)
    except Exception:
        return None


if __name__ == "__main__":
    # Exemple Pydantic minimal (hors dépendance)
    class Dummy:
        def __init__(self, **kw):
            self.__dict__.update(kw)
    print(extract("nom: Gaia, role: assistant", Dummy))
