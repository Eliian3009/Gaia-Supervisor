"""
dspy_pipeline.py - Intégration DSPy v2 (local-only, 100% offline).

Utilise un LM Ollama local (cfg("ollama_base") + cfg("chat_model")),
SANS aucune dépendance cloud. Les optimiseurs (MIPROv2, BootstrapFewShot)
sont disponibles mais NE doivent tourner que sur des données locales.

⚠️ Prérequis (à faire une fois, avec réseau) :
    pip install dspy-ai
Le runtime reste 100% local : aucun appel externe hors Ollama.

Fallback : si dspy non installé, on retombe sur gaia_common.ollama_chat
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


class DSpyUnavailable(Exception):
    pass


_LM = None  # singleton dspy.LM (lazy)


def get_lm(model: Optional[str] = None):
    """Retourne un dspy.LM pointant sur Ollama local (lazy, singleton)."""
    global _LM
    if _LM is not None:
        return _LM
    try:
        import dspy
    except ImportError:
        raise DSpyUnavailable("dspy non installe -> pip install dspy-ai")
    base = cfg("ollama_base", "http://127.0.0.1:11434")
    mdl = model or cfg("chat_model", "nemotron-nano:9b")
    # DSPy 2.x : LM Ollama local via api_base
    _LM = dspy.LM(model=f"ollama/{mdl}", api_base=base, api_key="local")
    return _LM


def get_signature():
    """Retourne la Signature DSPy v2 (lazy : dspy requis seulement ici)."""
    import dspy

    class RAGAnswer(dspy.Signature):
        """Répond à une question en utilisant le contexte fourni.

        context: extraits récupérés (Qdrant)
        question: la question de l'utilisateur
        answer: réponse concise et sourcée
        """
        context = dspy.InputField(desc="Extraits pertinents du vault (Qdrant)")
        question = dspy.InputField(desc="Question de l'utilisateur")
        answer = dspy.OutputField(desc="Réponse concise et sourcée")

    return RAGAnswer


class GaiaRAG:
    """Pipeline RAG DSPy v2 : retrieve (Qdrant) -> generate (Ollama local)."""

    def __init__(self, collection: str = "gaia_rag", top_k: int = 4):
        self.top_k = top_k
        self._store = None
        self._module = None
        try:
            from modules.vector_store import QdrantStore
            self._store = QdrantStore(collection=collection)
        except Exception:
            self._store = None

    def _build_module(self):
        if self._module is not None:
            return self._module
        import dspy
        lm = get_lm()
        dspy.configure(lm=lm)
        sig = get_signature()
        self._module = dspy.ChainOfThought(sig)
        return self._module

    def answer(self, question: str) -> str:
        """RAG complet : Qdrant retrieve + DSPy generate (local)."""
        try:
            import dspy  # déclenche DSpyUnavailable si absent
            mod = self._build_module()
            ctx = ""
            if self._store is not None:
                hits = self._store.search(question, top_k=self.top_k)
                ctx = "\n---\n".join(h["text"] for h in hits)
            pred = mod(context=ctx, question=question)
            return pred.answer
        except DSpyUnavailable:
            # fallback offline : ollama_chat brut
            return ollama_chat(
                [{"role": "user", "content": question}],
                model=cfg("chat_model"),
            )
        except Exception as e:
            return f"[GaiaRAG error] {e}"


# ── Optimiseur (optionnel, LOCAL ONLY) ───────────────────────
def bootstrap_fewshot(trainset: list, n: int = 4):
    """BootstrapFewShot (DSPy 2.x) sur données LOCALES uniquement.

    trainset : liste de dspy.Example(context=, question=, answer=).
    Ne jamais passer de données externes / API cloud.
    """
    import dspy
    lm = get_lm()
    dspy.configure(lm=lm)
    student = dspy.ChainOfThought(get_signature())
    if not trainset:
        return student
    opt = dspy.BootstrapFewShot(
        metric=lambda ex, pred, trace=None: ex.answer == pred.answer,
        max_bootstrapped_demos=n,
    )
    return opt.compile(student, trainset=trainset)


if __name__ == "__main__":
    g = GaiaRAG()
    print(g.answer("Quel est le rôle du Mini-PC dans le cluster Gaia ?"))
