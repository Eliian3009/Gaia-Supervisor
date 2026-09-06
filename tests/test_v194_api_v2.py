"""tests/test_v194_api_v2.py — V194 : API publique v2.

Valide modules/public_api_v2.py (zéro réseau, appel direct handle()) :
  1. /api/v2/health répond ok + schema_version='2.0'.
  2. /api/v2/version retourne la version du projet.
  3. /api/v2/memories pagine (page 1, per_page).
  4. route inconnue -> 404 typé (pas de traceback).
  5. compat /api/v1/* route vers v2 (schema 2.0).
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_health_schema():
    from modules import public_api_v2 as v2
    code, body = v2.handle("/api/v2/health")
    assert code == 200
    assert body["schema_version"] == "2.0"
    assert body["data"]["status"] == "ok"


def test_version():
    from modules import public_api_v2 as v2
    code, body = v2.handle("/api/v2/version")
    assert code == 200
    assert "version" in body["data"]


def test_memories_paginate():
    from modules import public_api_v2 as v2
    code, body = v2.handle("/api/v2/memories", params={"page": 1, "per_page": 5})
    assert code == 200
    d = body["data"]
    assert "items" in d and "page" in d and "total" in d
    assert d["page"] == 1


def test_route_inconnue_404_type():
    from modules import public_api_v2 as v2
    code, body = v2.handle("/api/v2/xxx")
    assert code == 404
    assert body["error"]["code"] == "not_found"
    assert "traceback" not in str(body).lower()


def test_compat_v1_vers_v2():
    from modules import public_api_v2 as v2
    code, body = v2.handle("/api/v1/health")
    assert code == 200
    assert body["schema_version"] == "2.0"


if __name__ == "__main__":
    test_health_schema()
    test_version()
    test_memories_paginate()
    test_route_inconnue_404_type()
    test_compat_v1_vers_v2()
    print("OK — test_v194_api_v2 standalone passed")
