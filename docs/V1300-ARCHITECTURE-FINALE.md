# Gaia-Opal V1000 → V1300 — Architecture Complète

> Fresh Ad-hoc Verification — **11/11 ALL PASS ✅** (HEAD d70f7f2)

## 📡 Architecture RF45 Edge-to-Cloud

| Couche | Composant | Port/RF45 | Module | V |
|-------|-----------|-----------|--------|---|
| **Edge HW** | Mini-PC tête (Ryzen9) | RJ45 10.0.0.2 | `edge/node_agent.py` | V801 |
| **Edge LLM** | LLM local Q4_K_M | :11435 | `edge/edge_llm.py` | V1010 |
| **Service Windows** | 24/7 background | -- | `edge/gaia_service.py` | V1110 |
| **Mesh RF45** | UDP multicast | 224.0.0.150:15050 | `kernel/transport.py` | V600 |
| **Multi-Agent** | 5 agents | -- | `kernel/multi_agent.py` | V601 |
| **Router** | Ollama→Edge→Nous | :11434/:11435 | `kernel/llm_router.py` | V1020 |
| **Monitoring** | HTTP health | :5500 | `core/monitoring.py` | V900.1 |
| **Updater** | Diff binaire | -- | `core/updater.py` | V1200 |
| **Build GA** | EXE + tag | -- | PyInstaller 6.21 | V1000 |

## 🔗 Chaîne d'inference (Trust=0)

```mermaid
flowchart LR
    A[PC Puissance 10.0.0.1 RTX4070Ti] -->|Ollama :11434| R[V1020 llm_router.py]
    R -->|fallback| B[Mini-PC 10.0.0.2]
    B --> C[V1010 edge_llm.py Q4_K_M :11435]
    C -->|offline OK| D[V1110 gaia_service.py 24/7]
    D -->|RF45| R
    subgraph "Windows Service (zero UAC)"
        D
        C
    end
    style A fill:#90caf9
    style B fill:#c5e1a5
    style R fill:#fff59d
    style D fill:#ce93d8
    style C fill:#ce93d8
```

## 🛠 Toolchain V1000

| Outil | Version | Usage |
|-------|---------|-------|
| Python | 3.11 (V1000 build) | PyInstaller + compileur |
| PyInstaller | 6.21.0 | Build EXE one-folder |
| OpenSSL | 3.5.7 | Certificat code-signing (V1300) |
| osslsigncode | 2.14 | Signature authenticode (V1300) |
| PyQt6 | -- | UI monitoring dashboard |
| numpy | 1.26.4 | Calculs métriques |

## 📦 Livrables

| Livrable | Chemin | Taille |
|----------|--------|--------|
| EXE GA | `dist/Gaia-Opal-10.0.0-opal-gaiafinal/Gaia-Opal-10.0.0-opal-gaiafinal.exe` | 70 MB |
| EXE Signed | `*-signed.exe` (optionnel V1300) | 70 MB |
| Installeur | `install_gaia_opal.{ps1,cmd}` | ~150 KB |
| Service | `edge/gaia_service.py` | 6.8 KB |
| Certificat | `certs/gaia-opal-codesign.{pfx,cer,key}` | 4 KB |

## 🪝 Hook V141 (CI locale)

| Check | Status |
|-------|--------|
| py_compile (11+ modules V1010-V1300) | ✅ OK |
| pytest oauth_skeleton | ✅ OK |
| git clean | ✅ |

## 🔄 Workflow de Mise à Jour (V1200)

```
1. cron hourly → core.updater.update_loop (check)
2. Nouvelle version → download diff (.patch)
3. User approval → bsdiff bspatch apply + backup .bak
4. Verify new EXE → rollback si fail
```

## 🏷 Tags & Commits

| Commit | Message |
|--------|---------|
| e38ee26 | V1010: edge/edge_llm.py |
| 144a3df | V1020: kernel/llm_router.py |
| 37bf4aa | V1040: installeurs Windows |
| b9011f0 | V1300-fix: .gitignore certs |
| d70f7f2 | V1200: core/updater.py |
| 2becf0e | merge V1300 (commit V1040) |
| 3348527 | docs V1000 GA |

Tag GA : `v10.0.0-opal-gaiafinal` (poussé)
