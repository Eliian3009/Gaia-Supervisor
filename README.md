# ▌GAIA·OPAL — Gaia-Supervisor v1.0.0-opal

Compagnon IA **local**, **100 % offline**, **Trust=0**, interface native Windows (PyQt6).
Vision, reconnaissance faciale, voix, agent quotidien, réseau, courriel — tout tourne sur ta machine.

> **Tag release :** `v1.0.0-opal` · **Entry point :** `GaiaOpal.exe` / `python gaia_opal.py`  
> **Référence :** [`archives/REFERENCE-Gaia-Opal-v1.0.0-opal.txt`](archives/REFERENCE-Gaia-Opal-v1.0.0-opal.txt)  
> **Arborescences :** [`archives/ARBORESCENCES-Gaia-Opal-v1.0.0-opal.txt`](archives/ARBORESCENCES-Gaia-Opal-v1.0.0-opal.txt)

---

## ✨ Principes

| Principe | Détail |
|----------|--------|
| **100 % offline** | Modèles et données sur `D:\Gaia` — aucun cloud obligatoire |
| **Trust=0** | Aucune action réseau sans confirmation humaine explicite |
| **UI native** | PyQt6 — **pas de page web** en usage normal |
| **Robustesse > perf** | Dégradation gracieuse, mode SIM si matériel absent |
| **Langue UI** | Français |

---

## 🖥️ Interface — 3 colonnes

```
┌──────────────┬─────────────────────────┬──────────────────┐
│   GAUCHE     │        CENTRE           │     DROITE       │
│   Modules    │   Contenu du module     │  État permanent  │
│   (21 apps)  │   apps/*/panel.py       │  status_column   │
└──────────────┴─────────────────────────┴──────────────────┘
```

La colonne droite affiche en continu : **CPU/RAM/GPU**, nœuds cluster (ping Mini-PC), Wi‑Fi/BT, caméras, micros, USB.

---

## 🚀 Démarrage (Windows)

### Utilisateur

```bat
Gaia-Opal.exe
rem ou
Lancer-GaiaOpal.bat
Lancer-GaiaOpal-Avec-Ollama.bat   rem + Ensure-Ollama.ps1
```

### Développeur

```bat
D:\Gaia\.venv\Scripts\python.exe gaia_opal.py
```

**Séquence au lancement :** `bootstrap` → `error_log` → préférences réseau (SIM auto) → `kernel.boot_os()` → interface PyQt6.

> ⚠️ **`supervisor.py` (:8001) est désactivé par défaut.** Escape dev uniquement :
> `set GAIA_ALLOW_WEB=1` puis `python supervisor.py`

### Prérequis

- Python 3.11 — venv `D:\Gaia\.venv` (cv2 **4.9**, pas Hermes 5.0)
- Ollama local (`nemotron-nano:9b`, `gemma4:12b`…)
- FFmpeg (vision / caméra)
- PyQt6

> **PYTHONPATH** : toujours vide ou via `core/env_guard.py` — ne pas lancer depuis le venv Hermes.

---

## 📱 Applications (21)

| ID | Module | Rôle |
|----|--------|------|
| cube | Cube | Dashboard central |
| chat | Chat | Ga-ia + ToolRegistry |
| network | Réseau | Wi‑Fi + Bluetooth (SIM / matériel réel) |
| mail | Courriel | Brouillons + SMTP Trust=0 |
| agenda | Agenda | Planification quotidienne |
| vision | Vision | Caméras + seuil facial |
| voice | Voix | STT/TTS local |
| health | Santé | Diagnostic système |
| home | Maison | Domotique |
| files | Fichiers | RAG + archives |
| terminal | Terminal | Appel direct ToolRegistry |
| dreams | Rêves | Cycles oniriques |
| studio3d | 3D | Génération STL |
| github | GitHub | Recherche repos |
| autopilot | Autopilot | Objectifs autonomes |
| skills | Skills | Hub Agent Skills |
| codegraph | Code Graph | Impact code |
| deploy | Deploy | Openship SIM |
| sense | Sense | RuView SIM |
| world | World | WorldMonitor SIM |
| fleet | Fleet | Orca multi-goals |

Registre : `apps/registry.py` · Panneaux : `apps/*/panel.py`

---

## 🛠️ ToolRegistry

~**151 outils** auto-découverts au boot via `kernel/tool.py` (`modules/` + `kernel/`).  
Inventaire détaillé : `REGISTRE.md`, `apps/tool_catalog.py`

Le chat Ga-ia déclenche les outils via `core/function_calling.py` :
`<<TOOL:{"name":...,"args":...}>>`

---

## 🌐 Réseau & Bluetooth

Module **Réseau** (`apps/network/panel.py`) :

| Toggle | Effet |
|--------|--------|
| **Mode simulation (dev)** | Données fictives `state/network_sim.json` |
| **Matériel réel** | `netsh` / Bluetooth Windows |
| **Forcer** | Confirmation Trust=0 ; si échec → recovery automatique |

Backend : `modules/network_devices.py`, `modules/bluetooth_devices.py`, `modules/network_force_recovery.py`

---

## ✉ Courriel (v1.0)

- **Brouillons** locaux (toujours disponibles)
- **SMTP** optionnel — identifiants chiffrés AES-GCM (`modules/email_client.py`)
- Serveurs dans `gaia.json` : `smtp_host`, `smtp_port`, `imap_host`
- **OAuth Microsoft** : prévu v1.1

---

## 🔌 Cluster Mini-PC (RJ45)

| Rôle | IP |
|------|-----|
| Puissance | `10.0.0.1` |
| Mini-PC (tête) | `10.0.0.2` |

Liaison **câble RJ45 direct** uniquement. Partage SMB `GaiaShare` → `D:\Gaia\share`.  
Scripts : `Configure-Puissance.ps1`, `Link-MiniPC.ps1`, `Make-Share.ps1`

---

## 🗺️ Milestones

| # | Fonctionnalité | État |
|---|----------------|------|
| M1 | Supervision caméra + vision | ✅ |
| M2 | Reconnaissance faciale | ✅ |
| M3 | Voix STT/TTS local | ✅ |
| M4 | Agent quotidien + agenda | ✅ |
| M5 | Multi-caméra | ⏳ matériel |
| M6 | **Gaia-Opal** UI native `.exe` | ✅ **v1.0.0-opal** |
| M7 | Présence proactive & alertes | ✅ |
| M8 | Multi-modalité documents | 📋 |
| M9 | Sécurité défensive | 📋 |
| M10 | Companion JARVIS | ✅ |
| M11 | Mémoire RAG par individu | ✅ |

**Post-v1.0 :** pipelines LLM (LiteLLM, DSPy, Qdrant), OAuth Microsoft Graph.

---

## 📂 Arborescence (résumé)

```text
Gaia-Supervisor/
├── gaia_opal.py              ★ ENTRY POINT UI
├── os.py                     Boot kernel (dev)
├── supervisor.py             Legacy web :8001 (désactivé par défaut)
├── bootstrap.py
│
├── apps/                     21 panneaux UI (registry.py, base.py, */panel.py)
├── ui/
│   ├── status_column.py      Colonne droite permanente
│   ├── panels/               Panneaux legacy (caméra, dashboard, 3D…)
│   └── widgets/              CRT, viewer 3D
│
├── core/                     gaia_common, pipes, memory_store, confirm_tokens…
├── kernel/                   boot, tool (ToolRegistry), node, audit…
├── modules/                  ~70 modules métier
│
├── installer/                MSI Inno Setup + README
├── archives/                 Référence + arborescences + zip
├── docs/tuto/                Tutoriel Gaia-Opal (captures)
├── skills/                   Agent Skills
├── tests/
└── build_opal.spec           → dist/Gaia-Opal/Gaia-Opal.exe
```

Arborescence complète : [`archives/ARBORESCENCES-Gaia-Opal-v1.0.0-opal.txt`](archives/ARBORESCENCES-Gaia-Opal-v1.0.0-opal.txt)

### Données runtime (`D:\Gaia\`)

```text
D:\Gaia\
├── config/gaia.json          Config unique (cfg/set_cfg)
├── config/email.json         Identifiants chiffrés
├── state/network_sim.json    État SIM réseau
├── faces/, models/, memory/, logs/
└── .venv/                    Python 3.11
```

---

## 🖥️ Build & installation

### EXE (PyInstaller)

```bat
D:\Gaia\.venv\Scripts\pyinstaller.exe build_opal.spec --noconfirm --clean
rem → dist\Gaia-Opal\Gaia-Opal.exe
```

### MSI (Inno Setup)

```bat
iscc installer\gaia_opal.iss
rem → dist\installer\Gaia-Opal-Setup.exe
rem Installe aussi GaiaOpal-Sources\ (code lisible)
```

Doc : [`installer/README-INSTALLATION.md`](installer/README-INSTALLATION.md)

---

## 🧪 Tests

```bash
bash tests/run.sh
python -m pytest tests/test_network_bt_sim.py tests/test_apps_smoke.py -q
python os.py audit    # Gaialyzer
```

---

## 🧱 Fichiers clés

| Fichier | Rôle |
|---------|------|
| `gaia_opal.py` | Entry point — boot kernel + GaiaOpalWindow |
| `apps/registry.py` | 21 apps + `build_panel()` |
| `apps/base.py` | `BaseAppPanel`, `call_tool()` |
| `ui/status_column.py` | Colonne état permanente |
| `core/gaia_common.py` | `cfg()`, `ok`/`err`, Ollama |
| `kernel/tool.py` | ToolRegistry |
| `kernel/boot.py` | `boot_os()` |
| `modules/network_devices.py` | Wi‑Fi + intrusions |
| `modules/email_client.py` | Courriel chiffré Trust=0 |

---

## 📚 Documentation

| Document | Contenu |
|----------|---------|
| [`archives/REFERENCE-Gaia-Opal-v1.0.0-opal.txt`](archives/REFERENCE-Gaia-Opal-v1.0.0-opal.txt) | Référence complète post-fusion |
| [`archives/ARBORESCENCES-Gaia-Opal-v1.0.0-opal.txt`](archives/ARBORESCENCES-Gaia-Opal-v1.0.0-opal.txt) | Arborescences détaillées |
| [`docs/tuto/TUTO-GAIA-OS-OPAL.md`](docs/tuto/TUTO-GAIA-OS-OPAL.md) | Tutoriel avec captures |
| [`docs/ENTRYPOINTS.md`](docs/ENTRYPOINTS.md) | Points d'entrée boot |
| [`REVIEW-BOUCLE-latest.md`](REVIEW-BOUCLE-latest.md) | Dernière boucle de relecture locale |
| [`REGISTRE.md`](REGISTRE.md) | Inventaire outils |

---

## 🔒 Sécurité

- **Trust=0** : jetons `core/confirm_tokens.py` pour envoi mail, forçage Wi‑Fi, etc.
- **Path traversal** : `core/security_utils.safe_join()`
- **Audit code** : `python os.py audit` (Gaialyzer)
- 100 % défensif — jamais offensif

---

*Gaia-Opal v1.0.0-opal · 100 % local · 21 apps · ~151 outils · UI française · aucune page web par défaut*
