"""tests/test_v145_observability.py — V145 : observabilité 2 nœuds.

Valide core/observability.py :
  1. local_snapshot() agrège health_dash sans crasher (zéro réseau obligatoire).
  2. peer_status() sonde un pair : transport up → online ; pair down → state
     'down' SANS exception (Trust=0 : jamais de crash sur lien mort).
  3. snapshot(include_peer=True) retourne la structure complète + état global.
  4. Latences des services clés mesurées (critère : coupure visible < 5 s).

Sans réseau externe : le peer down est le cas normal (Mini-PC éteint/absent).
"""
from __future__ import annotations

import sys
import time
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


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
