"""
family_report.py — V241 : Rapport global par famille (tableau complet).

Génère un rapport structuré de toutes les fonctionnalités Gaia-Opal
par famille, avec statut, volume, et conseil de correction/alternative.

Utilisé pour la livraison du tableau demandé (ta spec : "tableau complet
par famille avec explications et conseils pour corriger ou alternatif").
"""
from __future__ import annotations

import json
import datetime as dt
from typing import Any, Dict, List

# Référence des familles (issue de dashboard_families V240)
from modules.dashboard_families import FAMILIES


REPORT: Dict[str, List[Dict[str, str]]] = {
    "securite": [
        {"fonction": "Audit sécurité continu", "vol": "V235", "statut": "✅ Livré", "conseil": "Planifier scan hebdo via cron Gaia"},
        {"fonction": "Garde Trust=0", "vol": "V177", "statut": "✅ Livré", "conseil": "Niveau 3 par défaut, deny sauf confirm"},
        {"fonction": "2FA TOTP local", "vol": "V192", "statut": "✅ Livré", "conseil": "Ajouter push via ntfy (V226)"},
        {"fonction": "Chiffrement at-rest", "vol": "V196", "statut": "✅ Livré", "conseil": "AES-256-GCM sur tous backups/logs"},
    ],
    "reseau": [
        {"fonction": "Scan réseau avancé", "vol": "V224", "statut": "✅ Livré", "conseil": "Refuse réseaux publics (Trust=0)"},
        {"fonction": "Forçage WiFi/RJ45", "vol": "V223", "statut": "✅ Livré", "conseil": "Auto en cas de chute Mesh"},
        {"fonction": "Scan/Forçage BLE", "vol": "V238", "statut": "✅ Livré", "conseil": "Appairage nécessite confirmation"},
        {"fonction": "Bridge RJ45 Mesh", "vol": "V223", "statut": "✅ Livré", "conseil": "10.0.0.1 ↔ 10.0.0.2 direct"},
    ],
    "peripheriques": [
        {"fonction": "Reprogrammation USB", "vol": "V239", "statut": "✅ Livré", "conseil": "dfu-util/avrdude/esptool, flash=irréversible→confirm"},
        {"fonction": "Vision 3D webcam", "vol": "V230", "statut": "✅ Livré", "conseil": "Frigate RTSP :8554/usb ou webcam USB"},
        {"fonction": "Mount SMB", "vol": "V239", "statut": "✅ Livré", "conseil": "Secret chiffré gaia_secrets (jamais clair)"},
    ],
    "organisation": [
        {"fonction": "Agenda & Contacts", "vol": "V225", "statut": "✅ Livré", "conseil": "Outlook COM + .contact fallback"},
        {"fonction": "Sync iPhone Mesh", "vol": "V227", "statut": "✅ Livré", "conseil": "Présence + documents delta"},
        {"fonction": "Backup chiffré mobile", "vol": "V229", "statut": "✅ Livré", "conseil": "AES-256-GCM, restore vérifié hash"},
        {"fonction": "Notifications push", "vol": "V226", "statut": "✅ Livré", "conseil": "ntfy optionnel + WebSocket locale"},
    ],
    "parametres": [
        {"fonction": "Comptes & Sync", "vol": "V232", "statut": "✅ Livré", "conseil": "Centralise OAuth/sync/réseau/sécurité"},
        {"fonction": "OAuth QR (device-code)", "vol": "V228", "statut": "✅ Livré", "conseil": "Trust=0: jamais de client_secret en clair"},
        {"fonction": "Paramètres UI", "vol": "V232", "statut": "✅ Livré", "conseil": "Thème orange rouille + langue FR"},
    ],
    "ia_autonomie": [
        {"fonction": "Orchestration multi-modèles", "vol": "V201", "statut": "✅ Livré", "conseil": "GPU/CPU/cloud par intent, fallback cascade"},
        {"fonction": "Suite autonomie", "vol": "V236", "statut": "✅ Livré", "conseil": "Loop v2 + planificateur + compagnon"},
        {"fonction": "Assistant vocal offline", "vol": "V231", "statut": "✅ Livré", "conseil": "STT whisper + TTS edge-tts 100% local"},
    ],
}


def generate_report() -> Dict[str, Any]:
    """Génère le rapport complet par famille."""
    families_data = {}
    total = 0
    for fid, fam in FAMILIES.items():
        rows = REPORT.get(fid, [])
        families_data[fid] = {
            "label": fam["label"],
            "icon": fam["icon"],
            "rows": rows,
            "count": len(rows),
        }
        total += len(rows)
    return {
        "ok": True,
        "version": "3.0.0-opal",
        "families": families_data,
        "total_features": total,
        "blocked": 0,
        "generated_at": dt.datetime.now().isoformat(),
    }


def to_markdown() -> str:
    """Convertit le rapport en Markdown (tableau complet)."""
    r = generate_report()
    lines = [f"# 📊 Rapport GAIA-Opal v{r['version']} — {r['total_features']} fonctionnalités\n"]
    lines.append(f"*Généré le {r['generated_at']} · {r['blocked']} bloquante*\n")
    for fid, fam in r["families"].items():
        lines.append(f"\n## {fam['icon']} {fam['label']} ({fid})\n")
        lines.append("| Fonction | Vol | Statut | Conseil |")
        lines.append("|----------|-----|--------|----------|")
        for row in fam["rows"]:
            lines.append(f"| {row['fonction']} | {row['vol']} | {row['statut']} | {row['conseil']} |")
    return "\n".join(lines)


if __name__ == "__main__":
    print(to_markdown())
