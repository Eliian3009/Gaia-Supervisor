"""
mcp_client.py - MCP Client Gaia M10 (Mini-PC / Écran)
Appelle les outils distants sur Puissancegc.cfg("server_port")/mcp via JSON-RPC SSE.
"""
import sys
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import gaia_common as gc
import requests
import threading


class GaiaMCPClient:
    """Client MCP léger pour appeler les outils distants (Puissancegc.cfg("server_port")/mcp)."""
    
    def __init__(self, server_url: str = None):
        self.server_url = server_url or gc.cfg("mcp_server_url", f"http://10.0.0.1:{gc.cfg('server_port')}/mcp")
        self._lock = threading.Lock()
        self._initialized = False
    
    def _rpc(self, method: str, params: dict) -> dict:
        """Appel JSON-RPC 2.0 synchrone via HTTP POST."""
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": method,
            "params": params
        }
        try:
            r = requests.post(self.server_url, json=payload, timeout=30)
            r.raise_for_status()
            data = r.json()
            if "error" in data:
                return {"error": data["error"].get("message", str(data["error"]))}
            return data.get("result", {})
        except Exception as e:
            return {"error": str(e)}
    
    def call_tool(self, name: str, args: dict) -> dict:
        """Appelle un outil MCP distant."""
        return self._rpc("tools/call", {"name": name, "arguments": args})
    
    def get_resource(self, uri: str) -> str:
        """Lit une ressource MCP distante."""
        return self._rpc("resources/read", {"uri": uri})
    
    def list_tools(self) -> list:
        """Liste les outils disponibles sur le serveur."""
        return self._rpc("tools/list", {}).get("tools", [])
    
    def list_resources(self) -> list:
        """Liste les ressources disponibles."""
        return self._rpc("resources/list", {}).get("resources", [])


# Instance globale thread-safe
_mcp_client = None
_mcp_lock = threading.Lock()


def get_mcp_client(server_url: str = None) -> GaiaMCPClient:
    """Singleton thread-safe pour le client MCP."""
    global _mcp_client
    with _mcp_lock:
        if _mcp_client is None:
            _mcp_client = GaiaMCPClient(server_url)
        return _mcp_client


# Helpers pratiques pour les modules locaux
def mcp_rag_search(query: str, k: int = 5) -> dict:
    """Recherche RAG via MCP (fallback local si dispo)."""
    client = get_mcp_client()
    return client.call_tool("rag_search", {"query": query, "k": k})


def mcp_generate_response(prompt: str, model: str = "gemma4:12b") -> dict:
    """Génération LLM via MCP."""
    client = get_mcp_client()
    return client.call_tool("generate_response", {"prompt": prompt, "model": model})


def mcp_evaluate_answer(question: str, answer: str) -> dict:
    """Auto-évaluation via MCP."""
    client = get_mcp_client()
    return client.call_tool("evaluate_answer", {"question": question, "answer": answer})


def mcp_face_recognize(image_base64: str, threshold: float = 0.7) -> dict:
    """Reconnaissance faciale via MCP."""
    client = get_mcp_client()
    return client.call_tool("face_recognize", {"image_base64": image_base64, "threshold": threshold})


def mcp_get_config(key: str) -> str:
    """Récupère une config via MCP resource."""
    client = get_mcp_client()
    return client.get_resource(f"gaia://config/{key}")


# Test ad-hoc
if __name__ == "__main__":
    client = get_mcp_client()
    gc.log_event("auto", "MCP Client init:", client.server_url, "info")
    gc.log_event("auto", "Tools:", client.list_tools(), "info")
    gc.log_event("auto", "Resources:", client.list_resources(), "info")
    # Test rag_search
    r = mcp_rag_search("test", 2)
    gc.log_event("auto", "rag_search:", r, "info")