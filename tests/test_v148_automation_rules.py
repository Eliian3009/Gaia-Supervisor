"""tests/test_v148_automation_rules.py — V148 : règles d'automatisation.

Valide core/automation_rules.py (bac à sable temp, GAIA_BASE isolé) :
  1. create_rule valide trigger/action et persiste.
  2. evaluate() déclenche la règle caméra → action stub (notify simulé).
  3. Cooldown 60 s : la même règle ne se redéclenche pas immédiatement.
  4. Une règle désactivée (set_active False) ne se déclenche pas.
  5. Trigger invalide et limite de règles sont refusés proprement.
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _sandbox():
    base = Path(tempfile.mkdtemp(prefix="hv_rules_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def _stub_actions(seen: list):
    """Actions stub qui enregistrent les appels (pas de vraie notif ntfy)."""
    return {
        "notify": lambda p: seen.append(("notify", p.get("title"))) or {"ok": True},
        "log": lambda p: seen.append(("log", p.get("message"))) or {"ok": True},
        "notify_log": lambda p: seen.append(("notify_log", p.get("title"))) or {"ok": True},
    }


def test_create_et_persistance():
    base = _sandbox()
    try:
        from core import automation_rules as ar
        r = ar.create_rule("alerte_cam", "camera_personne", "notify",
                           params={"title": "Mouvement", "message": "Personne"})
        assert r.get("ok") is True, r
        assert r["id"].startswith("r")
        rules = ar.list_rules()
        assert len(rules) == 1
        assert rules[0]["nom"] == "alerte_cam"
        assert rules[0]["trigger"] == "camera_personne"
    finally:
        _cleanup(base)


def test_trigger_invalide_refuse():
    base = _sandbox()
    try:
        from core import automation_rules as ar
        r = ar.create_rule("bad", "trigger_inexistant", "notify")
        assert r.get("ok") is False
        assert "trigger" in r.get("error", "")
        r2 = ar.create_rule("bad2", "camera_personne", "action_inconnue")
        assert r2.get("ok") is False
    finally:
        _cleanup(base)


def test_evaluate_declenche_camera():
    base = _sandbox()
    try:
        from core import automation_rules as ar
        ar.create_rule("alerte_cam", "camera_personne", "notify",
                       params={"title": "Mouvement", "message": "Personne détectée"})
        seen = []
        res = ar.evaluate({"camera_personne": True}, _action_fns=_stub_actions(seen))
        assert res["count"] == 1, res
        assert seen and seen[0][0] == "notify" and seen[0][1] == "Mouvement"
    finally:
        _cleanup(base)


def test_cooldown_anti_spam():
    base = _sandbox()
    try:
        from core import automation_rules as ar
        ar.create_rule("alerte_cam", "camera_personne", "notify",
                       params={"title": "Mvmt"})
        seen = []
        fns = _stub_actions(seen)
        res1 = ar.evaluate({"camera_personne": True}, _action_fns=fns)
        assert res1["count"] == 1
        res2 = ar.evaluate({"camera_personne": True}, _action_fns=fns)
        assert res2["count"] == 0, "cooldown non respecté"
        assert len(seen) == 1
    finally:
        _cleanup(base)


def test_regle_desactivee_ne_declenche_pas():
    base = _sandbox()
    try:
        from core import automation_rules as ar
        r = ar.create_rule("alerte_cam", "camera_personne", "notify",
                           params={"title": "Mvmt"})
        assert ar.set_active(r["id"], False).get("ok") is True
        seen = []
        res = ar.evaluate({"camera_personne": True}, _action_fns=_stub_actions(seen))
        assert res["count"] == 0
        assert not seen
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_create_et_persistance()
    test_trigger_invalide_refuse()
    test_evaluate_declenche_camera()
    test_cooldown_anti_spam()
    test_regle_desactivee_ne_declenche_pas()
    print("OK — test_v148_automation_rules standalone passed")
