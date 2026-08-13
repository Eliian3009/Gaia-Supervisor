"""tests/test_v175_webhooks.py — V175 : webhooks & événements.

Valide core/webhooks.py (zéro réseau) :
  1. register() + emit() déclenche l'action liée à un événement.
  2. Plusieurs actions sur un même événement sont toutes appelées.
  3. handle_webhook() refuse si désactivé (Trust=0 par défaut).
  4. enable() + handle_webhook() déclenche via l'événement webhook:name.
  5. Une action en erreur ne casse pas les autres (isolation).
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_register_emit():
    from core import webhooks as wh
    calls = []
    wh.register("capteur:mouvement", lambda p: calls.append(p))
    r = wh.emit("capteur:mouvement", {"zone": "salon"})
    assert r["triggered"] == 1
    assert calls == [{"zone": "salon"}]


def test_multi_actions():
    from core import webhooks as wh
    a, b = [], []
    wh.register("evt:x", lambda p: a.append(1))
    wh.register("evt:x", lambda p: b.append(1))
    r = wh.emit("evt:x")
    assert r["triggered"] == 2
    assert len(a) == 1 and len(b) == 1


def test_webhook_desactive_par_defaut():
    from core import webhooks as wh
    wh.disable()
    r = wh.handle_webhook("mon_hook", {"x": 1})
    assert r.get("ok") is False
    assert "désactivés" in r.get("error", "")


def test_webhook_active_declenche():
    from core import webhooks as wh
    called = []
    wh.enable()
    wh.register("webhook:alerte", lambda p: called.append(p))
    r = wh.handle_webhook("alerte", {"niveau": "haut"})
    assert r["triggered"] == 1
    assert called and called[0]["niveau"] == "haut"
    wh.disable()


def test_action_en_erreur_isolee():
    from core import webhooks as wh
    ok = []
    wh.register("evt:err", lambda p: (_ for _ in ()).throw(RuntimeError("boom")))
    wh.register("evt:err", lambda p: ok.append(p))
    r = wh.emit("evt:err", {"k": "v"})
    assert r["triggered"] == 2
    assert any(not x["ok"] for x in r["results"])
    assert ok == [{"k": "v"}]


if __name__ == "__main__":
    test_register_emit()
    test_multi_actions()
    test_webhook_desactive_par_defaut()
    test_webhook_active_declenche()
    test_action_en_erreur_isolee()
    print("OK — test_v175_webhooks standalone passed")