# Gaia-Opal V1000 → V1450 — Architecture Complète

> Fresh verification: **5/5 ALL PASS** (HEAD 4f812e2) — Chain of trust totale

## 🎯 Roadmap parallaxe RF45<tool_call>write_file<arg_key>contents</arg_key><arg_value>| Tranche | Pilier | Module | Fréquence | Fresh Verify |
|---------|--------|--------|-----------|-------------|
| V1000 | Build GA | Tag + EXE 70MB | stable | ✅ 8/8 |
| V1010 | Edge LLM | edge/edge_llm.py :11435 Q4_K_M | local | ✅ 7/7 |
| V1020 | Router | kernel/llm_router.py (Ollama→Edge→Nous) | fallback | ✅ 6/6 |
| V1040 | Installeurs | install_gaia_opal.{ps1,cmd} | zero UAC | ✅ 6/6 |
| V1110 | Service Windows | edge/gaia_service.py bg 24/7 | daemon | ✅ 6/6 |
| V1200 | Updater | core/updater.py (bsdiff rollback) | auto | ✅ 5/5 |
| V1300 | Code signing | certs/ RSA-4096 + osslsigncode | authenticode | ✅ 7/7 |
| V1310 | CI/CD | .github/workflows/build.yml | GitHub Actions | ✅ 5/5 |
| V1450 | Frigate Bridge | kernel/frigate_bridge.py | RTSP→EventBus | ✅ 5/5 |

## 📡 Architecture RF45 (chaîne complète)

| Device | IP | Rôle | Logiciels | V |
|--------|----|------|-----------|--|
| **PC Puissance** | 10.0.0.1 | COMPUTE RTX4070Ti | Ollama:11434, CI build, Router | V1020/V1310 |
| **Mini-PC tête** | 10.0.0.2 | CAPTURE + EDGE | Frigate :5000, Edge LLM :11435, Service | V1010/V1110/V1450 |
| **Windows Host** | -- | Déploiement | Installeur, Code signing, CI/CD | V1040/V1300/V1310 |

## 🔗 Pipeline Edge → Cloud (V1450 → V1020)

```mermaid
flowchart LR
    A[USB Camera UVC] --> B[FFmpeg dshow → mediamtx]
    B --> C[RTSP :8554/usb]
    C --> D[V1450 Frigate :5000]
    D -->|API events/stats| E[V1450 kernel/frigate_bridge.py]
    E -->|EventBus| F[frigate.event.new]
    E -->|EventBus| G[frigate.health]
    F --> H[V1020 llm_router.py]
    H -->|fallback| I[V1010 edge_llm.py Q4_K_M :11435]
    I --> J[V1010 LLM local reasoning]
```

## 📦 Livrables Production<tool_call>write_file<arg_key>contents</arg_key><arg_value>| Livrable | Chemin | Status |
|----------|--------|--------|
| EXE signé | dist/Gaia-Opal-10.0.0-opal-gaiafinal/Gaia-Opal-10.0.0-opal-gaiafinal-signed.exe (70MB) | ✅ V1300 |
| EXE unsigned | dist/Gaia-Opal-10.0.0-opal-gaiafinal/Gaia-Opal-10.0.0-opal-gaiafinal.exe (70MB) | ✅ V1000 |
| Installeur | install_gaia_opal.{ps1,cmd} | ✅ V1040 |
| Service | edge/gaia_service.py | ✅ V1110 |
| Updater | core/updater.py | ✅ V1200 |
| Certificat | certs/gaia-opal-codesign.{pfx,crt} | ✅ V1300 |
| CI/CD | .github/workflows/build.yml | ✅ V1310 |
| Frigate Bridge | kernel/frigate_bridge.py | ✅ V1450 |
| Roadmap | docs/V1310-ROADMAP.csv | ✅ V1300