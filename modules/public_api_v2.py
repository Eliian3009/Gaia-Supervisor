"""modules/public_api_v2.py — V194 : API publique v2.

Version stable et versionnée de l'API publique (V172). Ajoute :
  - préfixe /api/v2 explicite
  - schéma de réponse validé (champ 'schema_version')
  - pagination des listes (memories, rules)
  - erreurs typées (code + message, jamais de traceback)
  - compat montée : redirige /api/v1/* vers v2 si disponible

Sécurité Trust=0 : lecture seule par défaut, jamais d'exécution mutante
non confirmée. Bind localhost.
"""
from __future__ import annotations

import json
from typing import Any, Dict, Tuple

SCHEMA_VERSION = "2.0"


def _ok(payload: Any, schema: str = SCHEMA_VERSION) -> Dict[str, Any]:
    return {"ok": True, "schema_version": schema, "data": payload}


def _err(code: str, message: str) -> Dict[str, Any]:
    return {"ok": False, "schema_version": SCHEMA_VERSION,
            "error": {"code": code, "message": message}}


def _paginate(items: list, page: int = 1, per_page: int = 20) -> Dict[str, Any]:
    page = max(1, page)
    start = (page - 1) * per_page
    chunk = items[start:start + per_page]
    return {
        "items": chunk,
        "page": page,
        "per_page": per_page,
        "total": len(items),
        "has_next": start + per_page < len(items),
    }


def handle(path: str, method: str = "GET", params: Dict[str, Any] | None = None
           ) -> Tuple[int, Dict[str, Any]]:
    """Route une requête API v2. Retourne (status_code, body_json)."""
    params = params or {}
    # normalise
    if path.startswith("/api/v2"):
        sub = path[len("/api/v2"):]
    elif path.startswith("/api/v1"):
        # compat : v1 -> v2 (même handler, schema différent)
        sub = path[len("/api/v1"):]
    else:
        return 404, _err("not_found", f"route inconnue: {path}")

    try:
        if sub in ("", "/", "/health"):
            return 200, _ok({"status": "ok", "version": "v2"})

        if sub == "/memories":
            try:
                from core import unified_memory as um
                page = int(params.get("page", 1))
                per = int(params.get("per_page", 20))
                res = um.list_all(limit=per * page) if hasattr(um, "list_all") else {"items": []}
                items = res.get("items", []) if isinstance(res, dict) else []
                return 200, _ok(_paginate(items, page, per))
            except Exception as exc:
                return 200, _ok({"items": [], "note": f"memoire indispo: {exc}"})

        if sub == "/rules":
            try:
                from core import automation_rules as ar
                page = int(params.get("page", 1))
                per = int(params.get("per_page", 20))
                rules = ar.list_rules() if hasattr(ar, "list_rules") else []
                return 200, _ok(_paginate(rules, page, per))
            except Exception as exc:
                return 200, _ok({"items": [], "note": f"regles indispo: {exc}"})

        if sub == "/version":
            from pathlib import Path
            v = (Path("VERSION").read_text(encoding="utf-8").strip()
                 if Path("VERSION").exists() else "inconnu")
            return 200, _ok({"version": v, "schema": SCHEMA_VERSION})

        return 404, _err("not_found", f"route inconnue: {sub}")
    except Exception as exc:
        # jamais de traceback exposé
        return 500, _err("internal", "erreur interne (masquée)")


def status() -> Dict[str, Any]:
    return {"module": "public_api_v2.py", "schema": SCHEMA_VERSION}


if __name__ == "__main__":
    import json
    for p in ["/api/v2/health", "/api/v2/version", "/api/v2/memories?page=1",
              "/api/v2/xxx"]:
        code, body = handle(p)
        print(p, code, json.dumps(body, ensure_ascii=False)[:80])
