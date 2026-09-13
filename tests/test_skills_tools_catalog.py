"""Skills hub — catalogue lecture seule, détection d'outils, pas d'attaque."""
from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT / "modules"))
    sys.path.insert(0, str(ROOT / "core"))


def test_catalog_includes_nmap_and_marks_offensive_as_info_only():
    from modules.installed_tools import TOOL_CATALOG, detect_installed_tools

    ids = {t["id"] for t in TOOL_CATALOG}
    assert "nmap" in ids
    assert "wireshark" in ids
    offensive = [t for t in TOOL_CATALOG if t.get("offensive")]
    assert offensive, "le catalogue doit lister les outils offensifs en info"
    for t in offensive:
        assert t.get("automation") == "refused"
        assert "offensif" in (t.get("note") or "").lower() or "refusé" in (t.get("note") or "").lower()

    report = detect_installed_tools()
    assert report.get("ok") is True
    assert report.get("mode") == "lecture_seule"
    assert isinstance(report.get("outils"), list)
    assert any(o["id"] == "nmap" for o in report["outils"])


def test_detect_does_not_execute_offensive_binaries():
    from modules import installed_tools as it

    calls: list[str] = []

    def fake_which(name):
        calls.append(name)
        return "/usr/bin/nmap" if name == "nmap" else None

    with patch.object(it.shutil, "which", side_effect=fake_which):
        report = it.detect_installed_tools()
    assert "msfconsole" not in calls
    assert "hydra" not in calls
    nmap = next(o for o in report["outils"] if o["id"] == "nmap")
    assert nmap["installe"] is True
    metasploit = next(o for o in report["outils"] if o["id"] == "metasploit")
    assert metasploit["installe"] is False
    assert metasploit["automation"] == "refused"


def test_no_offensive_runner_helpers():
    import modules.installed_tools as it

    assert not hasattr(it, "run_hydra")
    assert not hasattr(it, "run_metasploit")
    assert not hasattr(it, "launch_exploit")
