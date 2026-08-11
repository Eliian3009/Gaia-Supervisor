"""tests/test_v182_ha.py — V182 : haute disponibilité.

Valide core/high_availability.py (bac à sable GAIA_BASE, mocks observabilité/backup) :
  1. probe_nodes() retourne l'état des 2 nœuds.
  2. failover() refuse si le nœud cible est injoignable.
  3. failover() refuse sans backup valide (Trust=0).
  4. failover() bascule si cible saine + backup OK.
  5. auto_check() reprend le self si le peer actif est KO.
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
    base = Path(tempfile.mkdtemp(prefix="hv_ha_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    (base / "backups").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def _mock_observability(monkeypatch, peer_ok=True, self_status="ok"):
    import core.observability as obs
    monkeypatch.setattr(obs, "snapshot", lambda include_peer=True: {"global": self_status})
    monkeypatch.setattr(obs, "peer_status", lambda timeout=1.2: (
        {"ok": peer_ok, "peer_target": "10.0.0.2"}))


def _mock_backup(monkeypatch, has_backup=True):
    import core.gaia_backup as gb
    monkeypatch.setattr(gb, "list_backups", lambda: (
        [{"name": "gaia_20260811_120000"}] if has_backup else []))
    monkeypatch.setattr(gb, "backup", lambda tag="": {"ok": True, "name": "gaia_ha"})


def test_probe_nodes():
    base = _sandbox()
    try:
        from core import high_availability as ha
        # sans mock : appel réel (peer peut être KO, mais structure présente)
        r = ha.probe_nodes()
        assert "self" in r and "peer" in r
    finally:
        _cleanup(base)


def test_failover_refuse_injoignable(monkeypatch):
    base = _sandbox()
    try:
        _mock_observability(monkeypatch, peer_ok=False)
        _mock_backup(monkeypatch, has_backup=True)
        from core import high_availability as ha
        r = ha.failover("10.0.0.2")
        assert r.get("ok") is False
        assert "injoignable" in r.get("error", "")
    finally:
        _cleanup(base)


def test_failover_refuse_sans_backup(monkeypatch):
    base = _sandbox()
    try:
        _mock_observability(monkeypatch, peer_ok=True)
        _mock_backup(monkeypatch, has_backup=False)
        from core import high_availability as ha
        r = ha.failover("10.0.0.2")
        assert r.get("ok") is False
        assert "backup" in r.get("error", "")
    finally:
        _cleanup(base)


def test_failover_ok(monkeypatch):
    base = _sandbox()
    try:
        _mock_observability(monkeypatch, peer_ok=True)
        _mock_backup(monkeypatch, has_backup=True)
        from core import high_availability as ha
        ha._ACTIVE = None  # état propre
        r = ha.failover("10.0.0.2")
        assert r.get("ok") is True
        assert ha.active_node() == "10.0.0.2"
    finally:
        _cleanup(base)


def test_auto_check_reprend_self(monkeypatch):
    base = _sandbox()
    try:
        _mock_observability(monkeypatch, peer_ok=False, self_status="ok")
        _mock_backup(monkeypatch, has_backup=True)
        from core import high_availability as ha
        ha._ACTIVE = "10.0.0.2"  # peer était actif
        r = ha.auto_check()
        assert r.get("ok") is True
        assert ha.active_node() == ha._self_node()
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_probe_nodes()
    test_failover_refuse_injoignable()
    test_failover_refuse_sans_backup()
    test_failover_ok()
    test_auto_check_reprend_self()
    print("OK — test_v182_ha standalone passed")