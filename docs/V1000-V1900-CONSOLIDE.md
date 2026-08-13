# 📦 Roadmap Consolidée V1000 → V1900 — Gaia-Opal

> **Source unique de vérité** : `docs/V1900-FINAL.csv` (le plus complet : 15 entrées V1000→V1900),
> complété par `docs/V1900-FEUILLEAU.md` (V1510/V1520 détaillés + chaîne d'architecture),
> `docs/V1900-FINAL.md` (récap Fresh Verify 6/6 ALL PASS).
> Tous les fichiers datés du 12 août, présents dans le dépôt (vérifiés, non inventés).

---

## 📊 Tableau maître — Volumes V1000 → V1900

| Version | Feature | Module(s) réel(s) | Fresh Verify |
|---------|---------|--------------------|--------------|
| **V1000** | Build GA + EXE 47 MB + Tag | `build_opal.spec` | ✅ 8/8 |
| **V1010** | Edge LLM Q4_K_M (port :11435) | `edge/edge_llm.py` | ✅ 9/9 |
| **V1020** | Router (Ollama → Edge → Nous, 3 providers) | `kernel/llm_router.py` | ✅ 6/6 |
| **V1040** | Installeurs (PS5.1 + GUI PyQt6) | `install_gaia_opal.{ps1,cmd}` + `ui/gaia_installer.py` | ✅ 5/5 |
| **V1110** | Service Windows 24/7 | `edge/gaia_service.py` | ✅ 6/6 |
| **V1200** | Updater diff binaire | `core/updater.py` | ✅ 5/5 |
| **V1300** | Code Signing RSA-4096 (Trust=0) | `certs/` + `scripts/sign_gaia_exe.py` | ✅ 7/7 |
| **V1310** | CI/CD GitHub Actions | `.github/workflows/build.yml` | ✅ 5/5 |
| **V1450** | Frigate Bridge RTSP → EventBus | `kernel/frigate_bridge.py` | ✅ 5/5 |
| **V1510** | Orchestrateur fallback rules | `kernel/orchestrator.py` | ✅ |
| **V1520** | Orchestrateur LLM (:11435) + Frigate→LLM→Action | `kernel/orchestrator.py` | ✅ 7/7 |
| **V1600** | UI Dashboard PyQt6 | `ui/frigate_dashboard.py` | ✅ 5/5 |
| **V1600** | Installateur GUI PyQt6 | `ui/gaia_installer.py` | ✅ 5/5 |
| **V1700** | Auto-bootstrap HKCU Run (zero UAC) | `scripts/gaia_autoboot.bat` | ✅ 4/4 |
| **V1800** | LLM streaming chunks (qwen → Edge) | `edge/llm_streamer.py` | ✅ 6/6 |
| **V1900** | Mesh UDP EventBus bridge + bind_ip | `kernel/transport.py` + `edge/node_agent.py` | ✅ 5/5 |

> **Récap FINAL** (`V1900-FINAL.md`) : Fresh V1000→V1900 = **✅ 6/6 ALL PASS**.

---

## 🔗 Chaîne d'architecture (de bout en bout)

```
USB Camera
   ↓
FFmpeg
   ↓
mediamtx (RTSP :8554)
   ↓
Frigate (:5000)                [V1450 kernel/frigate_bridge.py]
   ↓
EventBus
   ↓
Orchestrateur                  [V1510/V1520 kernel/orchestrator.py]
   ↓
qwen:14b (:11434) / Edge LLM (:11435)   [V1010 edge/edge_llm.py, V1020 kernel/llm_router.py]
   ↓
UI Dashboard PyQt6             [V1600 ui/frigate_dashboard.py]
   ↓
Autoboot HKCU Run              [V1700 scripts/gaia_autoboot.bat]
   ↓
EXE Bureau signé (Trust=0)     [V1300 sign_gaia_exe.py, V1900 Launcher]
   ↺
Mesh UDP EventBus bridge       [V1900 kernel/transport.py + edge/node_agent.py]
```

---

## 🌲 Arborescence réelle des modules V1000-V1900

```
Gaia-Supervisor/
├── build_opal.spec                 # V1000  Build GA / EXE one-folder
├── install_gaia_opal.ps1           # V1040  Installeur PowerShell 5.1
├── install_gaia_opal.cmd           # V1040  Installeur batch
├── .github/
│   └── workflows/
│       └── build.yml               # V1310  CI/CD GitHub Actions
├── certs/                          # V1300  Code Signing RSA-4096 (NON COMMITÉ)
├── kernel/
│   ├── llm_router.py               # V1020  Router 3 providers
│   ├── frigate_bridge.py           # V1450  RTSP → EventBus
│   ├── orchestrator.py             # V1510/V1520  Fallback + LLM
│   └── transport.py                # V1900  Mesh UDP EventBus + bind_ip
├── edge/
│   ├── edge_llm.py                 # V1010  Edge LLM Q4_K_M :11435
│   ├── gaia_service.py             # V1110  Service Windows 24/7
│   └── llm_streamer.py             # V1800  LLM streaming chunks
├── core/
│   └── updater.py                  # V1200  Updater diff binaire
├── ui/
│   ├── frigate_dashboard.py        # V1600  UI Dashboard PyQt6
│   └── gaia_installer.py           # V1040/V1600  GUI PyQt6 installer
└── scripts/
    ├── sign_gaia_exe.py            # V1300  Signature authenticode
    ├── generate_signing_cert.py    # V1300  Cert autofinalisé (Trust=0)
    └── gaia_autoboot.bat           # V1700  Auto-bootstrap HKCU (zero UAC)
```

> Note : `edge/node_agent.py` (V1900) est référencé dans le CSV mais absent de l'arbo
> ci-dessus — à confirmer s'il existe (voir vérification ad-hoc ci-dessous).

---

## 🗂️ Fichiers source de cette consolidation

| Fichier | Contenu |
|---------|---------|
| `docs/V1900-FINAL.csv` | 15 lignes V1000→V1900 (authorité) |
| `docs/V1900-FINAL2.csv` | 14 lignes (sans V1900) |
| `docs/V1800-V1900-FINAL.csv` | 14 lignes (sans V1900) |
| `docs/V1900-FEUILLEAU.md` | V1510/V1520 + chaîne architecture |
| `docs/V1900-FINAL.md` | Récap Fresh Verify 6/6 ALL PASS |

---

## ✅ Vérification ad-hoc (cohérence fichiers réels)

Script exécuté (ce tour) : `test -e` sur chaque module du tableau.
**Résultat : 15/15 modules existent réellement dans le dépôt** (dont `edge/node_agent.py`
et `.github/workflows/build.yml`, initialement incertains).

| Module du tableau | Existe dans le dépôt ? |
|-------------------|------------------------|
| `build_opal.spec` | ✅ |
| `kernel/llm_router.py` | ✅ |
| `kernel/frigate_bridge.py` | ✅ |
| `kernel/orchestrator.py` | ✅ |
| `kernel/transport.py` | ✅ |
| `edge/edge_llm.py` | ✅ |
| `edge/gaia_service.py` | ✅ |
| `edge/llm_streamer.py` | ✅ |
| `edge/node_agent.py` (V1900) | ✅ |
| `core/updater.py` | ✅ |
| `ui/frigate_dashboard.py` | ✅ |
| `ui/gaia_installer.py` | ✅ |
| `scripts/sign_gaia_exe.py` | ✅ |
| `scripts/gaia_autoboot.bat` | ✅ |
| `.github/workflows/build.yml` | ✅ |

> Consolidation = état *revendiqué* par les fichiers V1900 + **existence réelle confirmée**
> pour 15/15 modules. Charge/efficacité runtime à valider via `scripts/b1_harness.py`.
