"""Boot config : plus de WARN « clé obligatoire absente » si un défaut code existe.

Bug Windows : installer/config/gaia.windows.json (profil partiel) + REQUIRED_KEYS
déclenchaient un WARN par clé alors que DEFAULTS / le profil suffisent.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _absents(problems: list) -> list[str]:
    return [
        p["key"]
        for p in problems
        if p.get("level") == "warning" and "clé obligatoire absente" in str(p.get("message", ""))
    ]


def test_partial_file_does_not_warn_when_code_default_exists():
    """Un gaia.json partiel (typique Windows) ne spam plus les clés qui ont un DEFAULTS."""
    from core.gaia_common import validate_config

    problems = validate_config(
        data={
            "device_profile": "windows",
            "self_ip": "10.0.0.1",
            "peer_ip": "10.0.0.2",
            "ollama_base": "http://127.0.0.1:11434",
            "ui_mode": "novice",
        }
    )
    assert _absents(problems) == []


def test_windows_installer_profile_has_no_missing_required_warns():
    """installer/config/gaia.windows.json validé comme data : 0 WARN clé obligatoire."""
    from core.gaia_common import validate_config

    raw = json.loads((ROOT / "installer" / "config" / "gaia.windows.json").read_text(encoding="utf-8"))
    problems = validate_config(data=raw)
    assert _absents(problems) == []


def test_defaults_include_json_transport_not_udp_bind():
    """8701 = JSON audit ; 15050 = UDP kernel. Les deux sont explicites dans DEFAULTS/constantes."""
    from core.gaia_common import DEFAULTS, JSON_TRANSPORT_PORT, UDP_MESH_PORT

    assert JSON_TRANSPORT_PORT == 8701
    assert UDP_MESH_PORT == 15050
    assert DEFAULTS["transport_port"] == JSON_TRANSPORT_PORT
    assert DEFAULTS["peer_port"] == JSON_TRANSPORT_PORT
    assert DEFAULTS["heartbeat_interval"] == 5.0
    from kernel.transport import DEFAULT_PORT

    assert DEFAULT_PORT == UDP_MESH_PORT
    assert DEFAULT_PORT != JSON_TRANSPORT_PORT


def test_empty_peer_ip_is_warning_not_boot_error():
    """DEFAULTS peer_ip="" (standalone) ne doit plus logger [config:peer_ip] ERROR au boot."""
    from core.gaia_common import DEFAULTS, validate_config

    assert DEFAULTS.get("peer_ip") == ""
    problems = validate_config(data={"peer_ip": ""})
    peer = [p for p in problems if p.get("key") == "peer_ip"]
    assert peer, "peer_ip vide doit rester visible (mesh optionnel)"
    assert all(p.get("level") != "error" for p in peer)
    assert any(p.get("level") == "warning" for p in peer)


def test_empty_server_host_stays_error():
    """server_host vide reste une vraie erreur (bind HTTP)."""
    from core.gaia_common import validate_config

    problems = validate_config(data={"server_host": "  "})
    host = [p for p in problems if p.get("key") == "server_host"]
    assert host
    assert host[0]["level"] == "error"


def test_transport_py_does_not_read_json_transport_port_for_udp():
    """GaiaTransport ne bind pas cfg('transport_port') — évite un remap Mini-PC silencieux."""
    src = (ROOT / "kernel" / "transport.py").read_text(encoding="utf-8")
    assert "GAIA_TRANSPORT_PORT" in src
    code = "\n".join(ln for ln in src.splitlines() if not ln.lstrip().startswith("#"))
    assert 'cfg("transport_port"' not in code
    assert "cfg('transport_port'" not in code
