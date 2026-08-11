"""
registry_v300.py — V244 : Registre complet GAIA-Opal V200→V300.

Inventaire de tous les modules livrés (familles + volumes + statut).
Point d'entrée unique pour la documentation finale et le tableau de bord.

Trust=0 : registre local, aucune donnée externe.
"""
from __future__ import annotations

import json
import datetime as dt
from typing import Any, Dict, List

# Inventaire (issu des livrables V201-V243 de cette session + V177-V200 existants)
MODULES: List[Dict[str, Any]] = [
    # === Existence (V177-V200, déjà livrés) ===
    {"vol": "V177", "famille": "securite", "module": "core.trust_guard", "label": "Garde Trust=0 (niveau 3)"},
    {"vol": "V184", "famille": "securite", "module": "core.pentest", "label": "Pentest automatisé (score 100)"},
    {"vol": "V185", "famille": "securite", "module": "core.gaia_secrets", "label": "Secrets chiffrés (jamais clair)"},
    {"vol": "V185", "famille": "securite", "module": "core.gdpr", "label": "RGPD export/effacement"},
    {"vol": "V192", "famille": "securite", "module": "core.mfa", "label": "2FA TOTP local"},
    {"vol": "V193", "famille": "securite", "module": "core.degraded_mode", "label": "Mode dégradé offline"},
    {"vol": "V196", "famille": "securite", "module": "core.encryption_at_rest", "label": "Chiffrement at-rest AES-256-GCM"},
    {"vol": "V197", "famille": "securite", "module": "core.plugin_verify", "label": "Vérification plugins signés"},
    {"vol": "V198", "famille": "securite", "module": "core.audit_log", "label": "Journal immuable hash-chaîné"},
    {"vol": "V194", "famille": "parametres", "module": "modules.public_api_v2", "label": "API locale v2"},
    {"vol": "V195", "famille": "parametres", "module": "core.i18n_ext", "label": "L10n AR/ZH + FR/EN/ES/DE"},
    {"vol": "V188", "famille": "organisation", "module": "modules.mobile_app", "label": "PWA mobile installable"},
    # === Nouveaux (V201-V243, cette session) ===
    {"vol": "V201", "famille": "ia_autonomie", "module": "modules.multi_llm_orchestrator", "label": "Orchestration multi-modèles (GPU/CPU/cloud)"},
    {"vol": "V223", "famille": "reseau", "module": "modules.wifi_force_recovery", "label": "Forçage WiFi/RJ45 auto"},
    {"vol": "V224", "famille": "reseau", "module": "core.network_sweep", "label": "Scan réseau avancé Mesh"},
    {"vol": "V225", "famille": "organisation", "module": "modules.sync_agenda", "label": "Sync agenda/contacts Windows"},
    {"vol": "V226", "famille": "organisation", "module": "modules.notifications", "label": "Notifications push (ntfy/WS)"},
    {"vol": "V227", "famille": "organisation", "module": "modules.mobile_sync", "label": "Sync iPhone Mesh"},
    {"vol": "V228", "famille": "parametres", "module": "modules.oauth_qr", "label": "OAuth QR device-code (Trust=0)"},
    {"vol": "V229", "famille": "organisation", "module": "modules.backup_mobile", "label": "Backup mobile chiffré"},
    {"vol": "V230", "famille": "peripheriques", "module": "modules.vision_3d", "label": "Vision 3D webcam"},
    {"vol": "V231", "famille": "ia_autonomie", "module": "modules.voice_assistant", "label": "Assistant vocal offline (whisper/edge-tts)"},
    {"vol": "V232", "famille": "parametres", "module": "modules.settings_hub", "label": "Paramètres unifiés (comptes/sync)"},
    {"vol": "V235", "famille": "securite", "module": "core.security_audit", "label": "Audit sécurité continu"},
    {"vol": "V236", "famille": "ia_autonomie", "module": "modules.autonomy_suite", "label": "Suite autonomie IA (loop v2, planner, compagnon)"},
    {"vol": "V237", "famille": "ia_autonomie", "module": "modules.product_suite", "label": "Suite produits (PWA/API/build)"},
    {"vol": "V238", "famille": "reseau", "module": "modules.ble_scan", "label": "Scan/Forçage BLE"},
    {"vol": "V239", "famille": "peripheriques", "module": "modules.usb_programmer", "label": "Reprogrammation/appairage USB"},
    {"vol": "V240", "famille": "parametres", "module": "modules.dashboard_families", "label": "Dashboard 6 familles"},
    {"vol": "V241", "famille": "parametres", "module": "modules.family_report", "label": "Rapport global par famille"},
    {"vol": "V242", "famille": "securite", "module": "modules.security_suite", "label": "Suite sécurité renforcée"},
    {"vol": "V243", "famille": "ia_autonomie", "module": "modules.product_finalize", "label": "Finalisation (kiosque/native/build/release)"},
]


def get_registry() -> Dict[str, Any]:
    """Retourne le registre complet groupé par famille."""
    families: Dict[str, List[Dict]] = {}
    for m in MODULES:
        families.setdefault(m["famille"], []).append(m)
    return {
        "ok": True,
        "version": "3.0.0-opal",
        "total": len(MODULES),
        "families": families,
        "at": dt.datetime.now().isoformat(),
    }


def get_families_summary() -> Dict[str, int]:
    """Compte les modules par famille."""
    counts: Dict[str, int] = {}
    for m in MODULES:
        counts[m["famille"]] = counts.get(m["famille"], 0) + 1
    return counts


def status() -> Dict[str, Any]:
    return {"ok": True, "module": "registry_v300.py",
            "total_modules": len(MODULES),
            "families": list(get_families_summary().keys())}


if __name__ == "__main__":
    reg = get_registry()
    print(json.dumps({"version": reg["version"], "total": reg["total"],
                      "families": get_families_summary()}, indent=2, ensure_ascii=False))
