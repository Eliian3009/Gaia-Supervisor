"""
litellm_pipeline.py - Routeur LLM unifié via LiteLLM (100% local, Ollama).

LiteLLM normalise l'appel à tous les providers (ollama, vllm, openai-compat)
derrière une seule API `completion()`. Ici on l'utilise UNIQUEMENT en local :
  - model = "ollama/<modele>" (cfg chat_model)
  - api_base = cfg("ollama_base")  (ex: http://127.0.0.1:11434 ou 10.0.0.1:11434)

⚠️ Prérequis (une fois, avec réseau) :
    pip install litellm
Le runtime reste LOCAL : aucun appel cloud (pas de clé API externe).

Fallback : si litellm absent, on retombe sur gaia_common.ollama_chat
(pas de crash à l'import ni à l'appel).

Conforme NORME : aucun chemin/IP en dur (via gaia_common.cfg).
"""

from typing import Optional

try:
    from gaia_common import cfg, ollama_chat
except Exception:
    def cfg(key, default=None):
        return default
    def ollama_chat(*a, **k):
        return ""


class LiteLLMUnavailable(Exception):
    pass


_model_cache = {}


def _resolve_model(model: Optional[str] = None) -> str:
    """Normalise en notation LiteLLM 'ollama/<modele>'."""
    mdl = model or cfg("chat_model", "nemotron-nano:9b")
    if not mdl.startswith("ollama/"):
        mdl = f"ollama/{mdl}"
    return mdl


def _api_base() -> str:
    return cfg("ollama_base", "http://127.0.0.1:11434")


def chat(messages: list, model: Optional[str] = None, temperature: float = 0.2,
         max_tokens: int = 1024, json_mode: bool = False, **kwargs) -> str:
    """Chat unifié via LiteLLM (Ollama local). Fallback ollama_chat.

    Le proxy est auto-sélectionné via proxy_manager (local cluster = direct).
    """
    try:
        import litellm
        from proxy_manager import proxy_for
        proxy = proxy_for(_api_base())
        resp = litellm.completion(
            model=_resolve_model(model),
            messages=messages,
            api_base=_api_base(),
            temperature=temperature,
            max_tokens=max_tokens,
            **({"response_format": {"type": "json_object"}} if json_mode else {}),
            **({"proxy": proxy} if proxy else {}),
            **kwargs,
        )
        return resp.choices[0].message.content
    except LiteLLMUnavailable:
        return ollama_chat(messages, model=model or cfg("chat_model"))
    except ImportError:
        return ollama_chat(messages, model=model or cfg("chat_model"))
    except Exception as e:
        try:
            return ollama_chat(messages, model=model or cfg("chat_model"))
        except Exception:
            return f"[LiteLLM error] {e}"


def complete(prompt: str, model: Optional[str] = None, **kwargs) -> str:
    """Helper rapide prompt->reponse."""
    return chat([{"role": "user", "content": prompt}], model=model, **kwargs)


# --- Routing multi-nœuds (cluster Gaia) ---
def chat_on(node_name: str, messages: list, model: Optional[str] = None, **kwargs) -> str:
    """Route la requête vers l'Ollama du nœud cible (IP via node registry).

    Permet au Mini-PC d'appeler le PC Puissance (10.0.0.1) ou Qdrant (10.0.0.2)
    sans hardcoder : on résout l'IP via kernel.node.
    """
    try:
        import kernel.node as kn
        reg = kn.get_node_registry()
        node = reg.get(node_name)
        if node:
            base = f"http://{node.ip}:11434"
            import litellm
            resp = litellm.completion(
                model=_resolve_model(model), messages=messages,
                api_base=base, temperature=kwargs.get("temperature", 0.2),
                max_tokens=kwargs.get("max_tokens", 1024),
            )
            return resp.choices[0].message.content
    except Exception:
        pass
    # fallback : Ollama local par défaut
    return chat(messages, model=model, **kwargs)


if __name__ == "__main__":
    print(complete("Dis bonjour en une phrase."))
