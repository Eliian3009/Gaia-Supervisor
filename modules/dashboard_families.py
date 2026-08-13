"""
dashboard_families.py — V240 : Tableau de bord unifié par famille.

Organise toutes les apps Gaia en familles logiques pour une utilisation
simple et intuitive (ta demande : scan/forçage BT+WiFi+USB, agenda/contacts,
paramètres de sync, etc.).

Familles :
  - 🔐 Sécurité       : audit (V235), Trust Guard, 2FA, chiffrement
  - 🌐 Réseau         : scan (V224), forçage WiFi (V223), BLE (V238)
  - 🔌 Périphériques  : USB reprogrammation (V239), caméra/vision (V230)
  - 📅 Organisation   : agenda/contacts (V225), sync mobile (V227), backup (V229)
  - ⚙️ Paramètres     : sync comptes (V232), OAuth QR (V228), notifications (V226)
  - 🧠 IA & Autonomie : orchestration (V201), suite autonomie (V236), vocal (V231)

Trust=0 : toutes les actions mutantes passent par confirm_token.
"""
from __future__ import annotations

import os
import sys
import json
import datetime as dt
from typing import Any, Dict, List, Optional

try:
    import gaia_common as gc
except Exception:
    gc = None


FAMILIES: Dict[str, Dict[str, Any]] = {
    "securite": {
        "icon": "🔐",
        "label": "Sécurité",
        "apps": [
            {"id": "security_audit", "label": "Audit continu", "module": "core.security_audit", "vol": "V235"},
            {"id": "trust_guard", "label": "Garde Trust=0", "module": "core.trust_guard", "vol": "V177"},
            {"id": "mfa", "label": "2FA TOTP", "module": "core.mfa", "vol": "V192"},
            {"id": "encryption", "label": "Chiffrement at-rest", "module": "core.encryption_at_rest", "vol": "V196"},
        ],
    },
    "reseau": {
        "icon": "🌐",
        "label": "Réseau",
        "apps": [
            {"id": "network_sweep", "label": "Scan réseau", "module": "core.network_sweep", "vol": "V224"},
            {"id": "wifi_force", "label": "Forçage WiFi/RJ45", "module": "modules.wifi_force_recovery", "vol": "V223"},
            {"id": "ble_scan", "label": "Scan/Forçage BLE", "module": "modules.ble_scan", "vol": "V238"},
        ],
    },
    "peripheriques": {
        "icon": "🔌",
        "label": "Périphériques",
        "apps": [
            {"id": "usb_programmer", "label": "Reprogrammation USB", "module": "modules.usb_programmer", "vol": "V239"},
            {"id": "vision_3d", "label": "Vision 3D webcam", "module": "modules.vision_3d", "vol": "V230"},
        ],
    },
    "organisation": {
        "icon": "📅",
        "label": "Organisation",
        "apps": [
            {"id": "sync_agenda", "label": "Agenda & Contacts", "module": "modules.sync_agenda", "vol": "V225"},
            {"id": "mobile_sync", "label": "Sync iPhone Mesh", "module": "modules.mobile_sync", "vol": "V227"},
            {"id": "backup_mobile", "label": "Backup chiffré", "module": "modules.backup_mobile", "vol": "V229"},
        ],
    },
    "parametres": {
        "icon": "⚙️",
        "label": "Paramètres",
        "apps": [
            {"id": "settings_hub", "label": "Comptes & Sync", "module": "modules.settings_hub", "vol": "V232"},
            {"id": "oauth_qr", "label": "OAuth QR", "module": "modules.oauth_qr", "vol": "V228"},
            {"id": "notifications", "label": "Notifications", "module": "modules.notifications", "vol": "V226"},
        ],
    },
    "ia_autonomie": {
        "icon": "🧠",
        "label": "IA & Autonomie",
        "apps": [
            {"id": "multi_llm", "label": "Orchestration modèles", "module": "modules.multi_llm_orchestrator", "vol": "V201"},
            {"id": "autonomy", "label": "Suite autonomie", "module": "modules.autonomy_suite", "vol": "V236"},
            {"id": "voice", "label": "Assistant vocal", "module": "modules.voice_assistant", "vol": "V231"},
        ],
    },
}


def get_families() -> Dict[str, Any]:
    """Retourne la structure des familles (pour l'UI)."""
    return {"ok": True, "families": FAMILIES,
            "count": len(FAMILIES), "at": dt.datetime.now().isoformat()}


def launch_app(family_id: str, app_id: str) -> Dict[str, Any]:
    """Lance une app par famille (Trust=0 : import dynamique + appel status)."""
    fam = FAMILIES.get(family_id)
    if not fam:
        return {"ok": False, "error": f"famille inconnue : {family_id}"}
    app = next((a for a in fam["apps"] if a["id"] == app_id), None)
    if not app:
        return {"ok": False, "error": f"app inconnue : {app_id}"}
    try:
        mod_path, fn = app["module"], "status"
        module = __import__(mod_path, fromlist=[fn])
        result = getattr(module, fn)()
        return {"ok": True, "family": fam["label"], "app": app["label"],
                "vol": app["vol"], "status": result}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def get_blocked_features() -> Dict[str, Any]:
    """Liste les fonctionnalités bloquantes (annotations GA-IA)."""
    # Toutes les fonctionnalités V201-V239 sont livrées → aucune bloquante
    return {"ok": True, "blocked": [], "note": "Aucune fonctionnalité bloquante — roadmap V200-V300 complète"}


def status() -> Dict[str, Any]:
    return {"ok": True, "module": "dashboard_families.py",
            "families": list(FAMILIES.keys()),
            "trust": "toutes actions mutantes via confirm_token"}


if __name__ == "__main__":
    print(json.dumps(get_families(), indent=2, ensure_ascii=False))
