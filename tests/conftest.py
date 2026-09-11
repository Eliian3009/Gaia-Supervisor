"""conftest.py — Isolation pytest partagée pour les tests Gaia-Supervisor.

Problème résolu :
  - Les tests de volume écrasent sys.modules['gaia_common'] avec un stub _FakeGC
    AU COLLECT (pour importer leur module cible sans le vrai gaia_common).
  - Sans restauration, les tests suivants reçoivent ce stub cassé -> AttributeError.
  - Certains tests réseau exécutent des commandes `netsh`/`ipconfig` RÉELLES
    qui coupent le WiFi de la machine hôte -> TRUST=0 NON RESPECTÉ.

Solution :
  - Cette autouse fixture (session-wide) restaure le VRAI gaia_common
    dans sys.modules APRÈS chaque test.
  - Les variables d'environnement GAIA_TEST_MODE=1, GAIA_NET_BACKEND=sim,
    GAIA_BT_BACKEND=sim sont forçées au niveau module pour garantir qu'AUCUN
    test n'exécute de commandes réseau réelles (netsh, ipconfig, ping, etc.).

Règle : les fichiers test_v1*.py qui écrasent sys.modules doivent TOUJOURS
sauvegarder l'original AVANT et le restaurer à la fin du module (via cette
fixture si possible, sinon try/finally).
"""
from __future__ import annotations

import os
import sys

import pytest

# --- Bootstrap sys.path (depuis tests/ vers racine repo) ---
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _d in ("", "core", "modules", "ui", "tools", "apps"):
    _p = os.path.join(_ROOT, _d) if _d else _ROOT
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

# --- Protection réseau : force le mode simulation pour TOUS les tests ---
# TRUST=0 : aucune commande réseau (netsh, ipconfig, ping, etc.) ne doit
# jamais être exécutée pour de vrai pendant les tests.
os.environ["GAIA_TEST_MODE"] = "1"
os.environ["GAIA_NET_BACKEND"] = "sim"
os.environ["GAIA_BT_BACKEND"] = "sim"
os.environ["GAIA_STANDALONE"] = "1"  # Mode standalone pour les tests

# S'assurer que GAIA_BASE pointe vers la racine du repo (pas un chemin dur)
if "GAIA_BASE" in os.environ:
    del os.environ["GAIA_BASE"]


@pytest.fixture(autouse=True)
def _reset_apps_registry_layout():
    """Layout persisté (Windows state/layout.json) ne doit pas fuir d'un test à l'autre.

    GaiaOpalWindow._load_layout_state() appelle set_panel_order() : sans reset,
    tests/gui/test_apps_smoke.py voit l'ordre machine (creation_hub avant chat).
    """
    try:
        import apps.registry as _reg

        _reg.set_panel_order([])
    except Exception:
        pass
    yield
    try:
        import apps.registry as _reg

        _reg.set_panel_order([])
    except Exception:
        pass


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


@pytest.fixture(autouse=True)
def _enforce_network_safety():
    """S'assure que les variables réseau restent en mode simulation pendant le test."""
    # Sauvegarde
    old_test_mode = os.environ.get("GAIA_TEST_MODE")
    old_net_backend = os.environ.get("GAIA_NET_BACKEND")
    old_bt_backend = os.environ.get("GAIA_BT_BACKEND")

    # Force le mode simulation (certains tests peuvent essayer de les modifier)
    os.environ["GAIA_TEST_MODE"] = "1"
    os.environ["GAIA_NET_BACKEND"] = "sim"
    os.environ["GAIA_BT_BACKEND"] = "sim"

    yield

    # Restaure (ou remet le mode sim si absent)
    if old_test_mode is None:
        os.environ.pop("GAIA_TEST_MODE", None)
    else:
        os.environ["GAIA_TEST_MODE"] = old_test_mode

    if old_net_backend is None:
        os.environ.pop("GAIA_NET_BACKEND", None)
    else:
        os.environ["GAIA_NET_BACKEND"] = old_net_backend

    if old_bt_backend is None:
        os.environ.pop("GAIA_BT_BACKEND", None)
    else:
        os.environ["GAIA_BT_BACKEND"] = old_bt_backend
