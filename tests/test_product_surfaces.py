"""Contrats surfaces produit (Julien) — 4 cibles + web/WhatsApp chat.

1. UI Windows Gaia-Opal : PyQt6, reste Python.
2. Runtime Windows+Linux : kernel/transport/services ; Rust = HTTP/mesh/FFI.
3. UI Linux Omarchy : lanceurs/config dédiés, pas un .bat Windows.
4. iPhone : chat seulement (pas les 34 apps).
5. Page web navigateur : opt-in Trust=0 (127.0.0.1:8001) chat-first.
6. WhatsApp : canal chat seulement — contrat `modules/whatsapp_chat.py`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def _json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def test_readme_lists_product_surfaces_and_chat_only_mobile():
    readme = _text("README.md")
    assert "Surfaces cibles" in readme or "surfaces cibles" in readme
    for needle in (
        "PyQt6",
        "Lancer-GaiaOpal.bat",
        "launch-gaia-opal.sh",
        "Omarchy",
        "chat seulement",
        "GAIA_ALLOW_WEB",
        "WhatsApp",
    ):
        assert needle in readme, needle
    assert "34 apps" in readme
    # iPhone / mobile ne doit pas être présenté comme la suite d'apps
    assert "iPhone" in readme
    assert "pas la suite" in readme.lower() or "pas les 34" in readme.lower()


def test_etat_documents_rust_python_split_and_surfaces():
    etat = _text("ETAT-PROJET.md")
    assert "Surfaces cibles" in etat or "surfaces cibles" in etat
    assert "chat seulement" in etat
    assert "WhatsApp" in etat
    assert "PyQt6" in etat
    assert "rust_core" in etat
    assert "gaia-network" in etat or "libgaia_network.so" in etat


def test_mobile_profile_is_chat_client_not_full_suite():
    mobile = _json("installer/config/gaia.mobile.json")
    assert mobile["device_profile"] == "mobile"
    assert mobile["node_kind"] == "client"
    assert mobile["register_as_node"] is False
    assert mobile.get("surface") == "chat"
    assert "self_ip" not in mobile


def test_iphone_deploy_readme_is_chat_only():
    doc = _text("deploy/iphone/README.md")
    assert "chat seulement" in doc.lower() or "CHAT SEULEMENT" in doc
    assert "34 apps" not in doc.lower() or "pas les 34" in doc.lower() or "pas la suite" in doc.lower()


def test_whatsapp_is_chat_channel_stub():
    """Canal cible : module contrat chat-only, pas la suite d'apps."""
    mod = ROOT / "modules" / "whatsapp_chat.py"
    assert mod.is_file()
    src = mod.read_text(encoding="utf-8")
    assert "SURFACE" in src or "surface" in src
    assert "chat" in src.lower()
    readme = _text("README.md")
    assert "WhatsApp" in readme
    assert "chat seulement" in readme.lower() or "chat-only" in readme.lower()


def test_web_surface_is_opt_in_localhost():
    src = _text("supervisor.py")
    assert 'os.environ.get("GAIA_ALLOW_WEB") != "1"' in src
    from core.gaia_common import DEFAULTS

    assert DEFAULTS["server_host"] == "127.0.0.1"
    assert int(DEFAULTS["server_port"]) == 8001
    os_py = _text("os.py")
    assert "GAIA_ALLOW_WEB" in os_py
    assert "core.web_chat:app" in os_py
    assert (ROOT / "core" / "web_chat.py").is_file()


def test_linux_omarchy_launcher_is_not_a_windows_port():
    sh = _text("scripts/launch-gaia-opal.sh")
    assert "Omarchy" in sh or "Wayland" in sh or "X11" in sh
    assert "DISPLAY=" not in sh
    assert ".bat" not in sh
    assert "gaia_opal_run.py" in sh
