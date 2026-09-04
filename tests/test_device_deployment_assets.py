"""Contrats des actifs de déploiement multi-appareils."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_nobara_script_has_safe_plan_mode():
    script = ROOT / "scripts" / "steam-setup.sh"
    bash = Path(r"C:\Program Files\Git\bin\bash.exe")
    result = subprocess.run(
        [str(bash), str(script), "--plan"],
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "dnf install" in result.stdout
    assert "steam" in result.stdout.lower()
    assert "heroic" in result.stdout.lower()
    assert "pip install heroic" not in result.stdout.lower()


def test_common_template_exposes_device_profile_and_private_mqtt():
    data = json.loads(
        (ROOT / "installer" / "config" / "gaia.json.template").read_text(encoding="utf-8")
    )

    assert data["device_profile"] == "auto"
    assert data["tablet_ip"] == ""
    assert data["mqtt_enabled"] is False
    assert data["mqtt_topic_prefix"] == "gaia/heartbeat"


def _load_json(relative: str) -> dict:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def test_installable_profiles_keep_canonical_nodes_and_clients_separate():
    windows = _load_json("installer/config/gaia.windows.json")
    minipc = _load_json("config/gaia.minipc.json")
    tablet = _load_json("installer/config/gaia.tablet.json")
    mobile = _load_json("installer/config/gaia.mobile.json")
    omarchy = _load_json("installer/config/gaia.omarchy.json")

    assert windows["device_profile"] == "windows"
    assert windows["node_kind"] == "canonical"
    assert windows["register_as_node"] is True

    assert minipc["device_profile"] == "minipc"
    assert minipc["node_kind"] == "canonical"
    assert minipc["register_as_node"] is True

    for profile, name in ((tablet, "tablet"), (mobile, "mobile"), (omarchy, "omarchy")):
        assert profile["device_profile"] == name
        assert profile["register_as_node"] is False

    assert tablet["node_kind"] == "client"
    assert tablet["server_host"] == "127.0.0.1"
    assert mobile["node_kind"] == "client"
    assert omarchy["node_kind"] == "isolated"


def test_ventoy_manifest_uses_real_try_omarchy_assets():
    manifest = json.loads(
        (ROOT / "installer" / "usb" / "ventoy-manifest.json").read_text(encoding="utf-8")
    )
    names = {item["name"] for item in manifest["artifacts"]}

    assert "Windows-11.iso" in names
    assert "Nobara.iso" in names
    assert "TryOmarchy.exe" in names
    assert "rootfs.ext4.zst" in names
    assert "vmlinuz-linux" in names
    assert "initramfs-linux.img" in names
    assert "omarchy.iso" not in {name.lower() for name in names}
    assert all(item["status"] in {"required", "optional"} for item in manifest["artifacts"])
