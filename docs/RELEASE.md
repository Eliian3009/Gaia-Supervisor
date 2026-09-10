# Release — Gaia-Opal v11.0.0

**Statut :** ✅ **PRÊT POUR DISTRIBUTION**  
**Date :** 2026-09-10  
**Commit :** `main` @ `ab5b2f4`  
**Branche :** `main`  
**Licence :** MIT  

---

## Résumé

| Domaine | Livrable |
|---------|----------|
| **Pentest Hub** | 50 boutons automatisés, 8 onglets, parsing, presets, batch, export |
| **RAG Documents** | Indexation et interrogation de documents locaux |
| **10 Skills** | pentest-lab, rag-query, runbook_rag, cyber_audit, etc. |
| **19 Providers** | Gestionnaire de providers IA enrichi |
| **Voix locale** | Module voice_engine + voice_assistant |
| **Reconnaissance faciale** | Faceplugin SDK intégré |
| **DeepTutor** | Module HKUDS intégré |
| **Thème cuivre/noir** | Glassmorphism + responsive |
| **DLL/SO** | gaia_network.dll + libgaia_network.so |
| **34 Apps** | Panneaux UI complets |

---

## Nouveautés v11

### Pentest Hub (`apps/pentest_hub/`)
- 50 boutons d'automatisation
- 8 onglets : Scan, Exploit, Rapport, Presets, Batch, Export, Config, Aide
- Parsing de résultats nmap/masscan
- Presets de scan personnalisés
- Exécution batch
- Export PDF/JSON

### RAG Documents (`apps/rag/`)
- Indexation de documents locaux (PDF, TXT, MD, DOCX)
- Recherche vectorielle via Qdrant
- Interface de interrogation en langage naturel
- Intégration Ollama pour les réponses

### Skills (10 nouveaux)
- `pentest-lab` — laboratoire de test d'intrusion
- `rag-query` — interrogation RAG
- `runbook_rag` — runbooks automatisés
- `cyber_audit` — audit cybersécurité
- `network_sweep` — balayage réseau
- `code_review` — revue de code
- `quality_audit` — audit qualité
- `loop_engineering` — boucle d'ingénierie
- `kill_coding` — application SOLID/TDD
- `trust-zero` — sécurité Trust=0

### Providers IA (19 providers)
- Ollama (local)
- OpenAI, Anthropic, Google, Mistral
- DeepSeek, Qwen, Yi, GLM
- Together, Groq, Perplexity
- Et plus via litellm

### Thème cuivre/noir
- Palette cuivre/noir avec glassmorphism
- Responsive adaptatif
- Mode expert/novice

### Modules natifs
- `gaia_network.dll` (Windows)
- `libgaia_network.so` (Linux)
- Bridge Rust FFI

---

## Fixes

- Timeout Ollama 30s → 120s pour gros modèles
- Contrôle réseau réel (WiFi, Bluetooth, USB)
- Caméra fonctionnelle avec obsensor
- Police 8514oem corrigée
- Network control + Camera fixes
- Point d'entrée unifié (`gaia_opal_run.py`)

---

## Known Issues

| ID | Description | Impact | Workaround |
|----|-------------|--------|------------|
| KI-001 | WiFi nécessite admin Windows | Moyen | Lancer en admin |
| KI-002 | Certains providers nécessitent clé API | Faible | Configurer dans settings |
| KI-003 | Build PyInstaller long (~10 min) | Faible | Patience |
| KI-004 | Reconnaissance faciale nécessite caméra | Faible | Brancher caméra |
| KI-005 | Mesh multi-nœuds en beta | Moyen | Utiliser en local |

---

## Build

```bash
# Windows
.venv\Scripts\activate
pyinstaller build_opal.spec --noconfirm --clean

# Linux
source .venv/bin/activate
pyinstaller build_opal.spec --noconfirm --clean
```

Artifacts : `dist/Gaia-Opal-v11.0.0/`

---

## Installation

```bash
# Windows
installer\Install-Gaia.bat

# Linux
./installer/setup.sh
```

---

## Tag Git

```bash
git tag -a v11.0.0 -m "Gaia-Opal v11.0.0 — Pentest Hub, RAG, 10 skills, 19 providers, thème cuivre/noir"
```

---

## Prérequis

- Python 3.11
- PyQt6 >= 6.6.0
- Ollama (local) ou clé API provider
- Windows 10/11 ou Linux

---

## Changelog complet

```
ab5b2f4 feat: thème cuivre/noir avec glassmorphism et responsive
18b2148 feat(pentest_hub): finalisation du panneau avec parsing, presets, batch et export
ca072f6 feat(pentest): ajout Pentest Hub + RAG + 10 skills — 50 boutons automatisés, 8 onglets
9d15341 feat: Enrichissement module Providers (19 providers)
19f9a31 feat: Module Gestionnaire de Providers IA
d7fd301 v10: Point d'entrée unifié + module Voix + intégrations
3520d0d docs: Ajout Superpowers au roadmap (Phase 7 & 8)
a894799 feat: Module Reconnaissance Faciale (Faceplugin SDK)
0ff5735 feat: Intégration DeepTutor (HKUDS) comme module
6bc06f6 v9.3: README, Roadmap, Synthèse complète
```
