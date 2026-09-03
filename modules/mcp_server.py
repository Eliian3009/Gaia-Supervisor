"""
mcp_server.py - MCP Server Gaia M10 (FastMCP optionnel sur Puissance).

Si le package `mcp` n'est pas installé, le module reste importable (MCP_AVAILABLE=False)
sans planter supervisor. Install optionnelle : pip install mcp
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

try:
    import gaia_common as gc
except ModuleNotFoundError:
    from core import gaia_common as gc

# Tools locaux via imports tolérants
try:
    import memory_store as ms
    MEMORY_OK = True
except Exception:
    ms = None
    MEMORY_OK = False

try:
    import face_engine as fe
    FACE_OK = True
except Exception:
    fe = None
    FACE_OK = False

try:
    import auto_eval
    AUTO_EVAL_OK = True
except Exception:
    auto_eval = None
    AUTO_EVAL_OK = False

try:
    from core import skills as skills_registry
    SKILLS_REGISTRY_OK = True
except Exception:
    skills_registry = None
    SKILLS_REGISTRY_OK = False

DEVELOPMENT_SKILLS = (
    "implement",
    "tdd",
    "code_review",
    "code-review-graph",
    "rag-query",
)

# FastMCP est optionnel — ne jamais faire planter l'import du module
FastMCP = None
MCP_AVAILABLE = False
MCP_IMPORT_ERROR = ""
for _imp in (
    "mcp.server.fastmcp",
    "mcp.server.fastmcp.server",
):
    try:
        mod = __import__(_imp, fromlist=["FastMCP"])
        FastMCP = getattr(mod, "FastMCP", None)
        if FastMCP is not None:
            MCP_AVAILABLE = True
            break
    except Exception as e:
        MCP_IMPORT_ERROR = str(e)
        FastMCP = None

if not MCP_AVAILABLE:
    # Stub minimal pour que `import mcp_server` réussisse
    class _StubMCP:
        def tool(self, *a, **k):
            def deco(fn):
                return fn
            return deco

        def resource(self, *a, **k):
            def deco(fn):
                return fn
            return deco

        def prompt(self, *a, **k):
            def deco(fn):
                return fn
            return deco

        def run(self, *a, **k):
            raise RuntimeError(
                "MCP indisponible — installe: pip install mcp  "
                f"(détail: {MCP_IMPORT_ERROR})"
            )

    mcp = _StubMCP()
else:
    mcp = FastMCP("gaia-orchestrator")


def info() -> dict:
    """Statut MCP server (contrat gaia_common)."""
    return gc.ok(
        module="mcp_server",
        available=MCP_AVAILABLE,
        import_error=MCP_IMPORT_ERROR or None,
        memory_ok=MEMORY_OK,
        face_ok=FACE_OK,
        auto_eval_ok=AUTO_EVAL_OK,
        skills_registry_ok=SKILLS_REGISTRY_OK,
    )


def status() -> dict:
    return info()


@mcp.tool()
def gaia_skills_list(query: str = "", limit: int = 20) -> dict:
    """Expose le catalogue des skills Gaia, sans exécuter leur contenu."""
    if not SKILLS_REGISTRY_OK or skills_registry is None:
        return {"error": "registre skills indisponible", "skills": []}
    try:
        result = skills_registry.match_skills(query, limit=limit) if query.strip() else skills_registry.list_skills()
        return {
            "ok": True,
            "query": query,
            "count": result.get("count", 0),
            "skills": result.get("hits" if query.strip() else "skills", [])[: max(1, min(limit, 100))],
        }
    except Exception as e:
        return {"ok": False, "error": str(e), "skills": []}


@mcp.tool()
def gaia_skill_get(name: str, max_chars: int = 16000) -> dict:
    """Charge le texte d'une skill Gaia pour contextualiser un assistant."""
    if not SKILLS_REGISTRY_OK or skills_registry is None:
        return {"ok": False, "error": "registre skills indisponible"}
    try:
        result = skills_registry.get_skill(name)
        if not result.get("ok"):
            return result
        body = result.get("body") or ""
        return {**result, "body": body[: max(1000, min(max_chars, 50000))], "truncated": len(body) > max_chars}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@mcp.tool()
def gaia_agents_list() -> dict:
    """Expose les agents UI et leurs domaines, sans lancer de tâche."""
    try:
        from core.agents import list_agents
        return {"ok": True, "agents": list_agents()}
    except Exception as e:
        return {"ok": False, "error": str(e), "agents": []}


@mcp.tool()
def gaia_tools_list(query: str = "", category: str = "", limit: int = 50) -> dict:
    """Expose les métadonnées d'outils Gaia, sans appeler les outils."""
    try:
        from kernel.tool import get_tool_registry
        registry = get_tool_registry()
        tools = registry.find(query=query.strip(), category=category.strip() or None)
        safe_limit = max(1, min(limit, 200))
        return {
            "ok": True,
            "query": query,
            "category": category,
            "count": len(tools),
            "tools": [tool.to_dict() for tool in tools[:safe_limit]],
        }
    except Exception as e:
        return {"ok": False, "error": str(e), "tools": []}


@mcp.tool()
def gaia_development_context(query: str = "", max_chars: int = 30000) -> dict:
    """Construit le contexte de développement Gaia avec les skills approuvés."""
    if not SKILLS_REGISTRY_OK or skills_registry is None:
        return {"ok": False, "error": "registre skills indisponible", "skills": []}
    try:
        names = list(DEVELOPMENT_SKILLS)
        if query.strip():
            matched = skills_registry.match_skills(query, limit=5).get("hits", [])
            names = list(dict.fromkeys([item["name"] for item in matched] + names))
        remaining = max(1000, min(max_chars, 100000))
        selected = []
        for name in names:
            result = skills_registry.get_skill(name)
            if not result.get("ok"):
                continue
            body = result.get("body") or ""
            body = body[:remaining]
            remaining -= len(body)
            selected.append({"name": name, "description": result.get("description", ""), "body": body})
            if remaining <= 0:
                break
        return {"ok": True, "query": query, "skills": selected, "agents": gaia_agents_list().get("agents", [])}
    except Exception as e:
        return {"ok": False, "error": str(e), "skills": []}


@mcp.tool()
def rag_search(query: str, k: int = 5) -> dict:
    """Recherche RAG centralisée (memory_store)."""
    if not MEMORY_OK or ms is None:
        return {"error": "memory_store indisponible", "results": []}
    try:
        results = ms.search(query, k=k)
        return {"results": results}
    except Exception as e:
        return {"error": str(e), "results": []}


@mcp.tool()
def generate_response(prompt: str, model: str = "gemma4:12b") -> dict:
    """Génération LLM lourde sur Puissance (4070 Ti)."""
    try:
        response = gc.ollama_chat(prompt, model=model)
        return {"response": response}
    except Exception as e:
        return {"error": str(e)}


@mcp.tool()
def evaluate_answer(question: str, answer: str) -> dict:
    """Évaluateur M14 (Juge/Avocat/Évaluateur)."""
    if not AUTO_EVAL_OK or auto_eval is None:
        return {"error": "auto_eval indisponible"}
    try:
        ev = auto_eval.AutoEvaluator()
        result = ev.evaluate(question, answer, {})
        return {
            "decision": result.decision.value,
            "judge_score": result.judge.score,
            "judge_justification": result.judge.justification,
            "flaws_count": len(result.devil.flaws),
            "flaws": result.devil.flaws[:5],
            "devil_summary": result.devil.summary,
            "action_plan": result.action_plan,
        }
    except Exception as e:
        return {"error": str(e)}


@mcp.tool()
def unreal_status_mcp() -> dict:
    """Statut pont Unreal Engine (projet + Remote Control)."""
    from modules.unreal_bridge import unreal_status
    return unreal_status()


@mcp.tool()
def unreal_generate_cpp_mcp(prompt: str, class_name: str = "") -> dict:
    """Génère du C++ UE5 via Ollama (workflow Hermes)."""
    from modules.unreal_bridge import unreal_generate_cpp
    return unreal_generate_cpp(prompt, class_name=class_name)


@mcp.tool()
def hermes_review_unreal_mcp(code: str, context: str = "") -> dict:
    """Revue C++ Unreal via portail Hermes."""
    from modules.unreal_bridge import hermes_review_unreal
    return hermes_review_unreal(code, context=context)


@mcp.tool()
def face_recognize(image_base64: str, threshold: float = 0.7) -> dict:
    """Reconnaissance faciale via face_engine."""
    if not FACE_OK or fe is None:
        return {"error": "face_engine indisponible"}
    try:
        import base64
        import cv2
        import numpy as np

        img_data = base64.b64decode(image_base64)
        frame = cv2.imdecode(np.frombuffer(img_data, np.uint8), cv2.IMREAD_COLOR)
        eng = fe.get_engine()
        faces = eng.detect_faces_robust(lambda: frame, n=3, min_presence=1)
        results = []
        for f in faces:
            name, score = eng.identify(f["embedding"])
            if score >= threshold:
                results.append({"name": name, "bbox": f["bbox"], "score": round(score, 2)})
        return {"faces": results}
    except Exception as e:
        return {"error": str(e)}


@mcp.resource("gaia://config/{key}")
def get_config(key: str) -> str:
    """Accès config gaia_common partagée."""
    return str(gc.cfg(key, ""))


@mcp.prompt()
def judge_prompt(question: str, answer: str) -> str:
    """Prompt contractuel pour Juge M14."""
    return f"""Tu es un JUGE impartial. Évalue la qualité de cette réponse.
Question: {question}
Réponse: {answer}
Critères: pertinence, complétude, cohérence, factualité.
Sortie JSON: {{"score": 0.0-1.0, "justification": "...", "criteria_scores": {{"relevance": 0.8, "completeness": 0.7, "coherence": 0.9, "factuality": 0.8}}}}"""


if __name__ == "__main__":
    if not MCP_AVAILABLE:
        print(f"MCP non installé: {MCP_IMPORT_ERROR}")
        print("Installe avec: pip install mcp")
        sys.exit(1)
    mcp.run(
        transport="sse",
        host=str(gc.cfg("mcp_host", "127.0.0.1")),
        port=int(gc.cfg("server_port", 8001)),
    )
