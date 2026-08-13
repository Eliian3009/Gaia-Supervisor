# 📊 Rapport GAIA-Opal v3.0.0-opal — 21 fonctionnalités

*Généré le 2026-08-11T13:40:45.587440 · 0 bloquante*


## 🔐 Sécurité (securite)

| Fonction | Vol | Statut | Conseil |
|----------|-----|--------|----------|
| Audit sécurité continu | V235 | ✅ Livré | Planifier scan hebdo via cron Gaia |
| Garde Trust=0 | V177 | ✅ Livré | Niveau 3 par défaut, deny sauf confirm |
| 2FA TOTP local | V192 | ✅ Livré | Ajouter push via ntfy (V226) |
| Chiffrement at-rest | V196 | ✅ Livré | AES-256-GCM sur tous backups/logs |

## 🌐 Réseau (reseau)

| Fonction | Vol | Statut | Conseil |
|----------|-----|--------|----------|
| Scan réseau avancé | V224 | ✅ Livré | Refuse réseaux publics (Trust=0) |
| Forçage WiFi/RJ45 | V223 | ✅ Livré | Auto en cas de chute Mesh |
| Scan/Forçage BLE | V238 | ✅ Livré | Appairage nécessite confirmation |
| Bridge RJ45 Mesh | V223 | ✅ Livré | 10.0.0.1 ↔ 10.0.0.2 direct |

## 🔌 Périphériques (peripheriques)

| Fonction | Vol | Statut | Conseil |
|----------|-----|--------|----------|
| Reprogrammation USB | V239 | ✅ Livré | dfu-util/avrdude/esptool, flash=irréversible→confirm |
| Vision 3D webcam | V230 | ✅ Livré | Frigate RTSP :8554/usb ou webcam USB |
| Mount SMB | V239 | ✅ Livré | Secret chiffré gaia_secrets (jamais clair) |

## 📅 Organisation (organisation)

| Fonction | Vol | Statut | Conseil |
|----------|-----|--------|----------|
| Agenda & Contacts | V225 | ✅ Livré | Outlook COM + .contact fallback |
| Sync iPhone Mesh | V227 | ✅ Livré | Présence + documents delta |
| Backup chiffré mobile | V229 | ✅ Livré | AES-256-GCM, restore vérifié hash |
| Notifications push | V226 | ✅ Livré | ntfy optionnel + WebSocket locale |

## ⚙️ Paramètres (parametres)

| Fonction | Vol | Statut | Conseil |
|----------|-----|--------|----------|
| Comptes & Sync | V232 | ✅ Livré | Centralise OAuth/sync/réseau/sécurité |
| OAuth QR (device-code) | V228 | ✅ Livré | Trust=0: jamais de client_secret en clair |
| Paramètres UI | V232 | ✅ Livré | Thème orange rouille + langue FR |

## 🧠 IA & Autonomie (ia_autonomie)

| Fonction | Vol | Statut | Conseil |
|----------|-----|--------|----------|
| Orchestration multi-modèles | V201 | ✅ Livré | GPU/CPU/cloud par intent, fallback cascade |
| Suite autonomie | V236 | ✅ Livré | Loop v2 + planificateur + compagnon |
| Assistant vocal offline | V231 | ✅ Livré | STT whisper + TTS edge-tts 100% local |
