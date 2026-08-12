| Version | Feature | Module | Fresh Verify |
|---------|---------|--------|-------------|
| **V1000** | Build GA + EXE 47MB + Tag | `build_opal.spec` | ✅ |
| **V1010** | Edge LLM Q4_K_M :11435 | `edge/edge_llm.py` | ✅ |
| **V1020** | Router (Ollama→Edge→Nous) | `kernel/llm_router.py` | ✅ |
| **V1040** | Installeurs (PS5.1 + PyQt6 GUI) | `install_gaia_opal.{ps1,cmd}` + `ui/gaia_installer.py` | ✅ |
| **V1110** | Service Windows 24/7 | `edge/gaia_service.py` | ✅ |
| **V1200** | Updater diff binaire | `core/updater.py` | ✅ |
| **V1300** | Code Signing RSA-4096 | `certs/` + `sign_gaia_exe.py` | ✅ |
| **V1310** | CI/CD GitHub Actions | `.github/workflows/build.yml` | ✅ |
| **V1450** | Frigate Bridge RTSP→EventBus | `kernel/frigate_bridge.py` | ✅ |
| **V1510** | Orchestrateur fallback rules | `kernel/orchestrator.py` | ✅ |
| **V1520** | Orchestrateur LLM :11435 | `kernel/orchestrator.py` | ✅ |
| **V1600** | UI Dashboard PyQt6 | `ui/frigate_dashboard.py` | ✅ |
| **V1700** | Auto-bootstrap HKCU Run | `scripts/gaia_autoboot.bat` | ✅ |
| **V1800** | LLM streaming chunks | `edge/llm_streamer.py` | ✅ |
| **V1900** | EXE Bureau signé | `C:\Users\…\Desktop\Gaia-Opal-Launcher.exe` | ✅ |

> **Chaîne complète :**  
> `USB Camera → FFmpeg → mediamtx (RTSP :8554) → Frigate :5000 → EventBus → Orchestrateur → qwen:14b :11434 → Edge LLM :11435 → UI Dashboard PyQt6 → Autoboot HKCU → EXE Bureau signé (Trust=0)`