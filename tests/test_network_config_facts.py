"""Faits réseau / comm lus dans les fichiers du dépôt (pas un LAN vivant).

Verrouille README + docs/RESEAU-ET-COMM.md contre une resync Mini-PC / Omarchy isolé
et contre la confusion UDP 15050 vs JSON 8701 vs UI :8080.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _json(relative: str) -> dict:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def _text(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_installer_windows_is_pc_puissance_10_0_0_1():
    data = _json("installer/config/gaia.windows.json")
    assert data["device_profile"] == "windows"
    assert data["node_kind"] == "canonical"
    assert data["register_as_node"] is True
    assert data["self_name"] == "pc-puissance"
    assert data["self_ip"] == "10.0.0.1"
    assert data["peer_ip"] == "10.0.0.2"
    assert data["self_role"] == "compute"


def test_minipc_json_is_cluster_head_not_omarchy_isolated():
    data = _json("config/gaia.minipc.json")
    assert data["device_profile"] == "minipc"
    assert data["node_kind"] == "canonical"
    assert data["register_as_node"] is True
    assert data["self_ip"] == "10.0.0.2"
    assert data["peer_ip"] == "10.0.0.1"
    assert data["self_name"] == "mini-pc"
    assert data["self_role"] == "head"
    assert data["transport_port"] == 8701
    assert data["peer_port"] == 8701
    assert data["qdrant_enabled"] is True
    assert data["mqtt_enabled"] is False
    assert data["ollama_base"] == "http://10.0.0.1:11434"
    assert data["ntfy_base"] == "http://10.0.0.1:2586"
    assert ":8080" not in data["ntfy_base"]


def test_omarchy_installer_profile_has_no_cluster_ip():
    data = _json("installer/config/gaia.omarchy.json")
    assert data["device_profile"] == "omarchy"
    assert data["node_kind"] == "isolated"
    assert data["register_as_node"] is False
    assert "self_ip" not in data
    assert "peer_ip" not in data


def test_tablet_and_mobile_are_clients_without_assigned_ip():
    tablet = _json("installer/config/gaia.tablet.json")
    mobile = _json("installer/config/gaia.mobile.json")
    assert tablet["node_kind"] == "client"
    assert tablet["tablet_ip"] == ""
    assert mobile["node_kind"] == "client"
    assert "self_ip" not in mobile


def test_gaia_common_cfg_mesh_rj45_only():
    import yaml

    cfg = yaml.safe_load(_text("gaia_common.cfg"))
    mesh = cfg["mesh"]
    assert mesh["nodes"] == ["pc-puissance", "mini-pc"]
    assert mesh["gateway"] == "10.0.0.1"
    assert mesh["link_policy"] == "rj45_only"


def test_defaults_keep_qdrant_and_mqtt_off_and_local_ollama():
    from core.gaia_common import DEFAULTS, OLLAMA_BASE_DEFAULT

    assert DEFAULTS["qdrant_enabled"] is False
    assert DEFAULTS["qdrant_url"] == "http://127.0.0.1:6333"
    assert DEFAULTS["mqtt_enabled"] is False
    assert DEFAULTS["mqtt_port"] == 1883
    assert DEFAULTS["server_port"] == 8001
    assert DEFAULTS["server_host"] == "127.0.0.1"
    assert DEFAULTS["ntfy_base"] == "http://10.0.0.1:2586"
    assert ":8080" not in DEFAULTS["ntfy_base"]
    assert OLLAMA_BASE_DEFAULT == "http://127.0.0.1:11434"
    assert DEFAULTS["transport_port"] == 8701
    assert DEFAULTS["peer_port"] == 8701


def test_kernel_transport_udp_multicast_default_is_15050():
    src = _text("kernel/transport.py")
    assert 'DEFAULT_MULTICAST_GROUP = "224.0.0.150"' in src
    assert 'os.environ.get("GAIA_TRANSPORT_PORT", "15050")' in src
    assert "class PeerTransport" in src
    assert "class GaiaTransport" in src


def test_gaia_transport_accepts_node_name_without_rebinding_udp():
    """Presets/tests passent node_name= ; le bind UDP reste 224.0.0.150:15050.

    8701 est la clé JSON transport_port / peer_port (audit), pas le bind UDP.
    """
    from kernel.transport import GaiaTransport, DEFAULT_MULTICAST_GROUP, DEFAULT_PORT

    t = GaiaTransport(node_name="pc-puissance", peer_ip="10.0.0.2", peer_port=8701)
    assert t.node_name == "pc-puissance"
    assert t._group == DEFAULT_MULTICAST_GROUP == "224.0.0.150"
    assert t._port == DEFAULT_PORT == 15050
    assert t.peer_port == 8701
    assert t.peer_ip == "10.0.0.2"
    # listen_port (kwargs historique) peut remap l'UDP ; 8701 JSON ne le fait pas seul
    remapped = GaiaTransport(node_name="mini-pc", listen_port=15051)
    assert remapped._port == 15051
    assert remapped.node_name == "mini-pc"
    st = t.status()
    assert st["link"] == "down"
    assert st["node"] == "pc-puissance"
    assert st["port"] == 15050


def test_edge_node_agent_mesh_port_default_15050():
    src = _text("edge/node_agent.py")
    assert 'os.environ.get("GAIA_MESH_PORT", "15050")' in src
    assert "224.0.0.150" in src


def test_observability_peer_status_fallback_port_8701():
    src = _text("core/observability.py")
    assert '_cfg("peer_port", 8701)' in src


def test_rust_core_binds_8080_not_ui():
    cli = _text("rust_core/src/cli.rs")
    assert "default_value_t = 8080" in cli
    assert 'default_value = "0.0.0.0"' in cli
    assert "Compute" in cli and "Rag" in cli and "Display" in cli and "Mobile" in cli
    main = _text("rust_core/src/main.rs")
    for route in (
        "/health",
        "/mesh/devices",
        "/mesh/ping",
        "/vector/search",
        "/security/token",
        "/persistence/get",
        "/ws",
    ):
        assert route in main
    mw = _text("rust_core/src/security/middleware.rs")
    assert '"/health"' in mw
    assert '"/mesh/devices"' in mw
    assert '"/mesh/ping"' not in mw.split("PUBLIC_PATHS")[1].split("];")[0]


def test_qdrant_compose_publishes_6333_not_grpc_host_port():
    compose = _text("deploy/mini-pc/docker-compose.yml")
    assert '"6333:6333"' in compose
    assert "QDRANT__SERVICE__GRPC_PORT=6334" in compose
    assert "6334:6334" not in compose
    assert '"8000:8000"' in compose


def test_minipc_env_example_is_linux_path_and_does_not_remap_udp():
    env = _text("config/.env.gaia-real.minipc.example")
    assert "D:\\Gaia" not in env
    assert "GAIA_BASE=$HOME/Gaia" in env
    assert "GAIA_SELF_IP=10.0.0.2" in env
    assert "GAIA_TRANSPORT_PORT=15050" in env
    assert "GAIA_TRANSPORT_PORT=8701" not in env
    assert "8701" in env  # commentaire JSON vs UDP


def test_canonical_network_doc_covers_required_topics():
    doc = _text("docs/RESEAU-ET-COMM.md")
    for heading in (
        "## 1. Plan d’adressage et rôles",
        "## 2. Ports (défauts code / templates)",
        "## 3. Modes de lien",
        "## 4. Bus et protocoles",
        "## 5. Fichiers env / exemples",
        "## 6. Windows vs Omarchy",
        "## 7. Routes HTTP rust-core",
    ):
        assert heading in doc, heading
    assert "gaia.omarchy.json" in doc
    assert "isolated" in doc
    assert "224.0.0.150" in doc
    assert "15050" in doc
    assert "8701" in doc
    assert "18991" in doc
    assert "rj45_only" in doc
    assert "PyQt6" in doc
    assert "2586" in doc
    assert "ntfy" in doc.lower()
    assert "aspirational" in doc.lower() or "**Aspirational**" in doc or "**aspirational**" in doc


def test_readme_does_not_confuse_omarchy_isolated_with_minipc():
    readme = _text("README.md")
    assert "docs/RESEAU-ET-COMM.md" in readme
    assert "config/gaia.minipc.json" in readme
    assert "gaia.omarchy.json" in readme
    assert "isolated" in readme
    assert "224.0.0.150:15050" in readme
    assert "8701" in readme
    assert "PyQt6" in readme
    # Ancien claim : Omarchy JSON = Mini-PC cluster
    assert "Omarchy Linux = Mini-PC" not in readme
