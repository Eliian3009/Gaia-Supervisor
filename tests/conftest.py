"""conftest.py — Isolation pytest partagée pour les tests de volume V10x-V14x.

Problème résolu : les tests de volume écrasent sys.modules['gaia_common'] avec
un stub _FakeGC AU COLLECT (pour importer leur module cible sans le vrai
gaia_common). Sans restauration, les tests suivants (v2, wasteland...) reçoivent
ce stub cassé -> AttributeError.

Solution : cette autouse fixture (session-wide) restaure le VRAI gaia_common
dans sys.modules APRÈS chaque test. Les modules cibles des tests de volume
gardent leur référence au stub (capturée à l'import), donc ils restent
fonctionnels ; les autres tests retrouvent le vrai module.

Règle : les fichiers test_v1*.py qui écrasent sys.modules doivent TOUJOURS
sauvegarder l'original AVANT et le restaurer à la fin du module (via cette
fixture si possible, sinon try/finally).
"""
from __future__ import annotations

import sys

import pytest


@pytest.fixture(autouse=True)
def _restore_gaia_common():
    """Restaure le vrai gaia_common après chaque test (session-safe)."""
    saved = sys.modules.get("gaia_common")
    yield
    # après le test, on remet l'original (None si absent à l'origine)
    if saved is None:
        sys.modules.pop("gaia_common", None)
    else:
        sys.modules["gaia_common"] = saved
