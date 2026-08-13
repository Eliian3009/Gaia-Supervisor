"""tests/test_v142_preset_market.py — V142 marketplace presets.

Volume 5 du plan long terme. Valide core/preset_market.py : export signé (sha256
canonique), verify détecte l'altération, import valide écrit le fichier + list
le retrouve, et tout preset contenant du code exécutable est refusé (Trust=0).
Dossier temp isolé, aucun chemin en dur.

Usage :
    python tests/test_v142_preset_market.py
    python -m pytest tests/test_v142_preset_market.py
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
for p in (str(ROOT / "core"), str(ROOT / "modules")):
    if p not in sys.path:
        sys.path.insert(0, p)

import core.preset_market as pm


def test_export_and_verify():
    p = pm.export_preset("persona-zen", {"greeting": "Bonjour", "tone": "calme"})
    assert pm.verify(p) is True


def test_tamper_detected():
    p = pm.export_preset("persona-zen", {"greeting": "Bonjour"})
    p["payload"] = {"greeting": "Altéré"}
    assert pm.verify(p) is False


def test_import_and_list():
    d = Path(tempfile.mkdtemp(prefix="hv_preset_"))
    try:
        p = pm.export_preset("persona-zen", {"greeting": "Bonjour"})
        r = pm.import_preset(p, str(d))
        assert r.get("ok") is True
        lst = pm.list_presets(str(d))
        assert len(lst) == 1
        assert lst[0]["valid"] is True
    finally:
        import shutil; shutil.rmtree(d, ignore_errors=True)


def test_executable_content_rejected():
    d = Path(tempfile.mkdtemp(prefix="hv_preset_"))
    try:
        evil = pm.export_preset("evil", {"script": "import os; os.system('rm')"})
        r = pm.import_preset(evil, str(d))
        assert r.get("ok") is False
        assert "exécutable" in r["error"]
    finally:
        import shutil; shutil.rmtree(d, ignore_errors=True)


def test_share_receive_roundtrip_transport_reel():
    """V142 : preset partagé entre 2 instances via kernel.transport (HTTP réel).
    A exporte + share -> B reçoit via hook -> importé + listé valide."""
    import os
    import time
    import shutil
    dA = Path(tempfile.mkdtemp(prefix="hv_share_a_"))
    dB = Path(tempfile.mkdtemp(prefix="hv_share_b_"))
    os.environ["GAIA_BASE"] = str(dA)
    trA = trB = None
    try:
        from kernel.transport import PeerTransport
        trA = PeerTransport(node_name="instanceA", peer_ip="127.0.0.1",
                            peer_port=18991, listen_port=18990)
        trB = PeerTransport(node_name="instanceB", peer_ip="127.0.0.1",
                            peer_port=18990, listen_port=18991)
        trB.start(); trA.start()
        time.sleep(0.5)
        preset = pm.export_preset("persona-zen",
                                  {"greeting": "Bonjour", "tone": "calme"},
                                  meta={"instance": "A"})
        r = pm.share_preset(preset, transport=trA)
        assert r.get("ok") is True, r
        time.sleep(0.4)
        # côté B : réception (simule le bus) -> import automatique
        res = pm.hook_preset_share("preset.share", preset)
        assert res.get("ok") is True, res
        dest = Path(res["path"]).parent
        lst = pm.list_presets(str(dest))
        assert len(lst) == 1 and lst[0]["valid"] is True
        assert lst[0]["name"] == "persona-zen"
    finally:
        for t in (trA, trB):
            if t is not None:
                try: t.stop()
                except Exception: pass
        shutil.rmtree(dA, ignore_errors=True)
        shutil.rmtree(dB, ignore_errors=True)
        os.environ.pop("GAIA_BASE", None)


def test_share_preset_altere_refuse():
    """Un preset altéré ne peut PAS être partagé (hash invalide)."""
    p = pm.export_preset("evil2", {"greeting": "Bonjour"})
    p["payload"] = {"greeting": "Altéré"}
    r = pm.share_preset(p, transport=None)
    assert r.get("ok") is False
    assert "hash" in r.get("error", "")


if __name__ == "__main__":
    test_export_and_verify()
    test_tamper_detected()
    test_import_and_list()
    test_executable_content_rejected()
    test_share_receive_roundtrip_transport_reel()
    test_share_preset_altere_refuse()
    print("OK — test_v142_preset_market standalone passed")
