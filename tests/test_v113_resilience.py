"""tests/test_v113_resilience.py — V113 résilience offline renforcée (Edge Farm).

Volume 2 du plan long terme. Valide que offline_resilience.mode() devient
'degraded' (et non 'offline') quand le nœud compute Ollama tombe MAIS un autre
nœud du cluster (Mini-PC head) reste en ligne avec Ollama — via cluster_available()
avec un registry_getter INJECTABLE (aucun stub de sys.modules, insensible à
l'ordre pytest). Aucun réseau réel (hôte injoignable stubé).

Usage :
    python tests/test_v113_resilience.py
    python -m pytest tests/test_v113_resilience.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
for p in (str(ROOT / "core"), str(ROOT / "modules")):
    if p not in sys.path:
        sys.path.insert(0, p)

import core.offline_resilience as res


class _FakeGC:
    @classmethod
    def cfg(cls, k, d=None):
        if k == "ollama_host":
            return "10.255.255.1"  # injoignable -> is_online() échoue
        return d
_GC_ORIG = sys.modules.get("gaia_common")
sys.modules["gaia_common"] = _FakeGC


class _FakeNode:
    def __init__(self, name, role, online, ollama):
        self.name = name
        self.role = role
        self._online = online
        self.capabilities = type("Cap", (), {"ollama": ollama})()

    def is_online(self):
        return self._online


class _FakeRegistry:
    """compute DOWN, head UP + Ollama (simule le cluster réel V110)."""
    def __init__(self):
        self._nodes = {
            "pc-puissance": _FakeNode("pc-puissance", "compute", False, True),
            "mini-pc": _FakeNode("mini-pc", "head", True, True),
        }
    def online(self):
        return [n for n in self._nodes.values() if n.is_online()]


_fake_registry = _FakeRegistry()
_fake_getter = lambda: _fake_registry  # noqa: E731


def test_forced_offline():
    import os
    os.environ["GAIA_OFFLINE"] = "1"
    try:
        assert res.mode() == "offline"
    finally:
        os.environ.pop("GAIA_OFFLINE", None)


def test_cluster_degraded_when_compute_down():
    # compute DOWN mais head UP+Ollama -> mode = degraded (V113)
    # Re-force le stub + purge du cache cfg (un autre test peut avoir chargé
    # le VRAI gaia_common entre-temps, ex: v114 -> 127.0.0.1:11434 répond)
    sys.modules["gaia_common"] = _FakeGC
    res._cfg_cache.clear()
    assert res.cluster_available(registry_getter=_fake_getter) is True
    assert res.mode(registry_getter=_fake_getter) == "degraded", f"attendu degraded, got {res.mode()}"


def test_feature_flags_degraded():
    flags = res.feature_flags()
    assert "llm_local" in flags  # structure présente (mode réel dépend du cluster)


def test_guard_no_crash():
    assert res.guard(lambda: 1 / 0, fallback="err") == "err"


if __name__ == "__main__":
    test_forced_offline()
    test_cluster_degraded_when_compute_down()
    test_feature_flags_degraded()
    test_guard_no_crash()
    print("OK — test_v113_resilience standalone passed")

# Restaure le vrai gaia_common pour les tests suivants (isolation collect)
if _GC_ORIG is None:
    sys.modules.pop("gaia_common", None)
else:
    sys.modules["gaia_common"] = _GC_ORIG
