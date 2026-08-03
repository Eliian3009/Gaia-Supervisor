"""
mcp_server.py - MCP Server Gaia M10 (FastMCP sur Puissancegc.cfg("server_port")/mcp)
Expose: rag_search, generate_response, evaluate_answer, face_recognize, get_config
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import gaia_common as gc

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

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("gaia-orchestrator")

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
            "action_plan": result.action_plan
        }
    except Exception as e:
        return {"error": str(e)}

@mcp.tool()
def face_recognize(image_base64: str, threshold: float = 0.7) -> dict:
    """Reconnaissance faciale via face_engine."""
    if not FACE_OK or fe is None:
        return {"error": "face_engine indisponible"}
    try:
        import base64, cv2, numpy as np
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
    # Lancement: python -m modules.mcp_server  (port MCP dédié, PAS :8001)
    port = int(gc.cfg("mcp_port", 8765))
    mcp.run(transport="sse", host="127.0.0.1", port=port)