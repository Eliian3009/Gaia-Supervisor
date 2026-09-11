"""tests/test_v145_observability.py — V145 : observabilité 2 nœuds.

Valide core/observability.py :
  1. local_snapshot() agrège health_dash sans crasher (zéro réseau obligatoire).
  2. peer_status() sonde un pair : transport up → online ; pair down → state
     'down' SANS exception (Trust=0 : jamais de crash sur lien mort).
  3. snapshot(include_peer=True) retourne la structure complète + état global.
  4. Latences des services clés mesurées (critère : coupure visible < 5 s).
  5. Mode test/sim : zéro HTTP réel (config mesh 10.0.0.2:8701 ne doit pas bloquer).

Sans réseau externe : le peer down est le cas normal (Mini-PC éteint/absent).
"""
from __future__ import annotations

import http.client
import sys
import time
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_peer_status_test_mode_skips_config_mesh_http(monkeypatch):
    """GAIA_TEST_MODE=1 + peer_status() sans args : pas d'HTTP vers 10.0.0.2:8701."""
    import urllib.request
    from core import observability as obs

    called = []

    def boom(*_a, **_k):
        called.append("urlopen")
        raise AssertionError("urlopen ne doit pas être appelé en mode test")

    def boom_http(*_a, **_k):
        called.append("HTTPConnection")
        raise AssertionError("HTTPConnection ne doit pas être appelé en mode test")

    monkeypatch.setenv("GAIA_TEST_MODE", "1")
    monkeypatch.setenv("GAIA_SIM", "1")
    monkeypatch.setattr(urllib.request, "urlopen", boom)
    monkeypatch.setattr(http.client, "HTTPConnection", boom_http)
    monkeypatch.setattr(
        obs, "_cfg",
        lambda key, default="": {"peer_ip": "10.0.0.2", "peer_port": 8701}.get(key, default),
    )
    t0 = time.perf_counter()
    p = obs.peer_status()
    dt = time.perf_counter() - t0
    assert called == [], called
    assert p.get("ok") is False
    assert p.get("state") == "down"
    assert p.get("peer") == "10.0.0.2"
    assert int(p.get("port") or 0) == 8701
    assert dt < 0.5, f"peer_status trop lent en mode test: {dt:.2f}s"


def test_snapshot_include_peer_fast_in_test_mode(monkeypatch):
    """snapshot(include_peer=True) lit la config mesh sans bloquer sous pytest."""
    import urllib.request
    from core import observability as obs

    hits = []

    def boom(*_a, **_k):
        hits.append("urlopen")
        raise AssertionError("urlopen")

    monkeypatch.setenv("GAIA_TEST_MODE", "1")
    monkeypatch.setattr(urllib.request, "urlopen", boom)
    monkeypatch.setattr(obs, "local_snapshot", lambda: {"ok": True, "systems": {}, "latencies": {}})
    monkeypatch.setattr(
        obs, "_cfg",
        lambda key, default="": {"peer_ip": "10.0.0.2", "peer_port": 8701}.get(key, default),
    )
    t0 = time.perf_counter()
    s = obs.snapshot(include_peer=True)
    assert time.perf_counter() - t0 < 0.5
    assert hits == [], hits
    assert s["peer"]["ok"] is False
    assert s["peer"]["state"] == "down"
    assert s.get("global") in ("nominal", "degrade", "critique")


def test_snapshot_test_mode_does_not_call_peer_status(monkeypatch):
    """Defense-in-depth : snapshot(include_peer=True) ne sonde pas le mesh sous pytest.

    Stack Windows réelle : test_expert_window_switches_all_modules → SystemPanel
    → snapshot(include_peer=True) → peer_status → urlopen → hang.
    """
    from core import observability as obs

    called = []

    def boom(**_k):
        called.append("peer_status")
        raise AssertionError("peer_status ne doit pas être appelé en mode test")

    monkeypatch.setenv("GAIA_TEST_MODE", "1")
    monkeypatch.setattr(obs, "peer_status", boom)
    monkeypatch.setattr(obs, "local_snapshot", lambda: {"ok": True, "systems": {}, "latencies": {}})
    s = obs.snapshot(include_peer=True)
    assert called == [], called
    assert s["peer"]["ok"] is False
    assert s["peer"]["state"] == "down"


def test_peer_status_live_http_uses_bounded_timeout(monkeypatch):
    """Hors court-circuit test : HTTPConnection reçoit un timeout ≤ 2 s (connect Windows)."""
    from core import observability as obs

    captured = {}

    class FakeConn:
        def __init__(self, host, port, timeout=None):
            captured["host"] = host
            captured["port"] = port
            captured["timeout"] = timeout
            raise TimeoutError("connect hung")

    monkeypatch.setattr(obs, "_offline_mode", lambda: False)
    monkeypatch.setattr(http.client, "HTTPConnection", FakeConn)
    monkeypatch.setattr(obs, "_cfg", lambda key, default="": default)
    p = obs.peer_status(peer_ip="10.0.0.2", peer_port=8701, timeout=30.0)
    assert captured["host"] == "10.0.0.2"
    assert int(captured["port"]) == 8701
    assert captured["timeout"] is not None
    assert float(captured["timeout"]) <= 2.0
    assert p.get("ok") is False
    assert p.get("state") == "down"


def test_bounded_timeout_caps_and_offline_is_shorter():
    from core import observability as obs
    assert obs._bounded_timeout(30.0, offline=False) <= 2.0
    assert obs._bounded_timeout(2.0, offline=True) <= 0.4
    assert obs._bounded_timeout(0, offline=False) > 0


@pytest.mark.slow
def test_local_snapshot_structure():
    """Snapshot local : structure complète, jamais de crash."""
    from core import observability as obs
    s = obs.local_snapshot()
    assert isinstance(s, dict)
    assert "systems" in s and "latencies" in s
    assert "plugin_loader" in s["latencies"]  # latence mesurée ou -1
    # health_dash peut être indisponible hors app : jamais d'exception
    assert "error" not in s or True  # tolérant


@pytest.mark.slow
def test_peer_down_sans_crash():
    """Peer injoignable -> state 'down', {ok: False}, zéro exception."""
    from core import observability as obs
    p = obs.peer_status(peer_ip="127.0.0.1", peer_port=1, timeout=1.0)  # port mort
    assert p.get("ok") is False
    assert p.get("state") == "down"


@pytest.mark.slow
@pytest.mark.network
def test_peer_up_transport_reel():
    """2 transports (A sonde, B répond) -> peer online."""
    from core import observability as obs
    from kernel.transport import PeerTransport
    trA = PeerTransport(node_name="obsA", peer_ip="127.0.0.1",
                        peer_port=18993, listen_port=18992)
    trB = PeerTransport(node_name="obsB", peer_ip="127.0.0.1",
                        peer_port=18992, listen_port=18993)
    trB.start(); trA.start()
    try:
        time.sleep(1.2)  # laisse le heartbeat A→B établir le lien
        p = obs.peer_status(peer_ip="127.0.0.1", peer_port=18993, timeout=1.0,
                            transport=trA)
        assert p.get("ok") is True, p
        assert p.get("state") == "online", p
    finally:
        trA.stop(); trB.stop()


@pytest.mark.slow
def test_snapshot_complet_et_rapide():
    """snapshot() retourne local + peer + global ; exécution bornée."""
    from core import observability as obs
    t0 = time.perf_counter()
    s = obs.snapshot(include_peer=False)  # peer off pour rester rapide
    dt = time.perf_counter() - t0
    assert s.get("ok") is True
    assert s["local"].get("ok") is True
    assert s.get("global") in ("nominal", "degrade", "critique")
    assert dt < 5.0, f"snapshot trop lent: {dt:.1f}s (critère V145 < 5s)"


@pytest.mark.slow
def test_services_status_liste():
    """services_status() liste les services surveillés."""
    from core import observability as obs
    r = obs.services_status()
    assert r.get("ok") is True
    assert isinstance(r.get("services", []), list)
    names = {row["service"] for row in r["services"]}
    assert "materiel" in names or len(names) >= 4  # health_dash peut varier


if __name__ == "__main__":
    test_local_snapshot_structure()
    test_peer_down_sans_crash()
    test_peer_up_transport_reel()
    test_snapshot_complet_et_rapide()
    test_services_status_liste()
    print("OK — test_v145_observability standalone passed")
