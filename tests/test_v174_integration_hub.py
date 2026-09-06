"""tests/test_v174_integration_hub.py — V174 : intégrations tierces.

Valide core/integration_hub.py (zéro réseau externe, tests locaux) :
  1. list() retourne les intégrations déclarées avec état réel.
  2. probe() : intégration inconnue -> erreur propre.
  3. enable() refuse une intégration NON déclarée (Trust=0).
  4. disable() est idempotent et sûr.
  5. enable() d'une intégration avec module inexistant -> erreur claire.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_list_retourne_integrations():
    from core import integration_hub as ih
    r = ih.list()
    assert r["ok"] is True
    assert r["count"] >= 1
    for it in r["integrations"]:
        assert "id" in it and "title" in it


def test_probe_inconnue():
    from core import integration_hub as ih
    r = ih.probe("integ_inexistante")
    assert r.get("ok") is False
    assert "inconnue" in r.get("error", "")


def test_enable_non_declaree_refuse():
    from core import integration_hub as ih
    r = ih.enable("hack_arbitraire")
    assert r.get("ok") is False
    assert "non déclarée" in r.get("error", "")


def test_disable_idempotent():
    from core import integration_hub as ih
    # désactiver une intégration jamais activée est sans danger
    r = ih.disable("pi")
    assert r.get("ok") is True
    r2 = ih.disable("pi")
    assert r2.get("ok") is True


def test_enable_module_inexistant():
    from core import integration_hub as ih
    # ajoute une intégration déclarée avec un module inexistant (monkeypatch)
    fake_reg = [{"id": "fake_integ", "title": "Fake", "module": "module_qui_n_existe_pas",
                 "status": "sim", "trust": "safe"}]
    orig = ih._registry
    ih._registry = lambda: fake_reg
    try:
        r = ih.enable("fake_integ")
        assert r.get("ok") is False
        assert "module introuvable" in r.get("error", "")
    finally:
        ih._registry = orig


if __name__ == "__main__":
    test_list_retourne_integrations()
    test_probe_inconnue()
    test_enable_non_declaree_refuse()
    test_disable_idempotent()
    test_enable_module_inexistant()
    print("OK — test_v174_integration_hub standalone passed")