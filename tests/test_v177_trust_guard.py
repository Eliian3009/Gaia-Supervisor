"""tests/test_v177_trust_guard.py — V177 : garde-fous Trust.

Valide core/trust_guard.py (zéro dépendance, déterministe) :
  1. level() mappe chaque action à son niveau Trust.
  2. check() -> allow pour niveaux 0/1 par défaut.
  3. check() -> ask pour niveau 2 (plugins) par défaut.
  4. check() -> deny pour niveau 3 (réseau/wipe) sauf allowlist.
  5. policy() override une politique ; audit() trace les décisions.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_levels():
    from core import trust_guard as tg
    assert tg.level("memory:read") == 0
    assert tg.level("plugin:run") == 2
    assert tg.level("network:out") == 3
    assert tg.level("action_inconnue") == 3  # par défaut élevé (safe)


def test_allow_niveaux_faibles():
    from core import trust_guard as tg
    assert tg.check("memory:read")["decision"] == "allow"
    assert tg.check("memory:write")["decision"] == "allow"
    assert tg.check("config:write")["decision"] == "allow"


def test_ask_niveau_2():
    from core import trust_guard as tg
    r = tg.check("plugin:run")
    assert r["decision"] == "ask"
    assert r["level"] == 2


def test_deny_niveau_3_sauf_allowlist():
    from core import trust_guard as tg
    r = tg.check("network:out")
    assert r["decision"] == "deny"
    # allowlist explicite (hôte de confiance) bascule en allow
    r2 = tg.check("network:out", {"allow": True})
    assert r2["decision"] == "allow"


def test_policy_override_et_audit():
    from core import trust_guard as tg
    tg.policy(3, "ask")
    assert tg.check("system:wipe")["decision"] == "ask"
    tg.policy(3, "deny")  # restaure défaut
    a = tg.audit("network:out", False, "refusé")
    assert a.get("ok") is True
    rep = tg.report()
    assert rep["audit_size"] >= 1


if __name__ == "__main__":
    test_levels()
    test_allow_niveaux_faibles()
    test_ask_niveau_2()
    test_deny_niveau_3_sauf_allowlist()
    test_policy_override_et_audit()
    print("OK — test_v177_trust_guard standalone passed")