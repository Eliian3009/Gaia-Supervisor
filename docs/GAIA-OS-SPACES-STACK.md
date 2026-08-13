# Gaia-OS — stack fonctionnelle HF Spaces

*Comment compléter les 21 apps Gaia-Opal avec les Spaces HF — **sans remplacer** l'offline-first.*

**Règle d'or :** `local` → `Ollama` → `HF Space` (opt-in) → jamais cloud pour mail/réseau/maison.

---

## Tableau maître — 21 apps

| # | App | Statut | Gap | Module local | Space HF | Outil `call_tool` | Rendu fonctionnel quand |
|---|-----|:------:|-----|--------------|----------|-------------------|-------------------------|
| 1 | **Cube** | ✅ ok | — | `ui_cube` | — | — | Toujours |
| 2 | **Chat** | ✅ ok | — | Ollama + tools | — | — | Ollama up |
| 3 | **Autopilot** | ✅ ok | — | `agent_loop` | trace-commons | `hf_trace_donate` | Queue goals |
| 4 | **Skills** | ✅ ok | — | 19× `SKILL.md` | trace-commons | `hf_trace_donate` | Toujours |
| 5 | **Code Graph** | 🟡 sim | impact réel | `code_review_graph_bridge` | — | — | Repo local indexé |
| 6 | **Deploy** | 🟡 sim | Openship terrain | `openship_deploy` | — | — | Autopilot + Trust |
| 7 | **Sense** | 🟡 sim | ESP32 RuView | `ruview_bridge` | — | — | Matériel v1.2 |
| 8 | **World** | 🟡 sim | feed live | `worldmonitor_feed` | — | — | SIM offline OK |
| 9 | **Fleet** | 🟡 sim | multi-agent | `orca_orchestrator` | cc-traces (doc) | — | SIM + patterns MCP |
| 10 | **Fichiers** | 🟠 partial | **OCR M8** | `rag_docs` | **Unlimited-OCR** | `hf_ocr` | RAG local + OCR HF |
| 11 | **Terminal** | ✅ ok | — | ToolRegistry | — | — | Toujours |
| 12 | **Agenda** | ✅ ok | — | `daily_agent` | — | — | Toujours |
| 13 | **Réseau** | 🟠 partial | Windows terrain | `network_devices` | — | — | **Jamais cloud** |
| 14 | **Courriel** | ✅ ok | gates M365 | `oauth_graph` | — | — | **Jamais cloud** |
| 15 | **3D** | 🟠 partial | GPU / STL lourd | `gaia_3d` | **TRELLIS.2** | `hf_mesh_3d` | Local + mesh cloud |
| 16 | **Rêves** | ✅ ok | GPU image | `image_gen` | Omni-Image-Editor | `hf_image_edit` | SD local · Omni cloud opt-in |
| 17 | **Santé** | ✅ ok | télémétrie M11 | `hardware_diag` | pagarsky (schéma) | — | Toujours |
| 18 | **GitHub** | ✅ ok | — | `github_search` | — | — | Réseau sortant |
| 19 | **Vision** | 🟠 partial | scène lourde | `face_engine` | **Mage-VL** | `hf_scene_describe` | Caméra + VQA HF |
| 20 | **Voix** | ✅ ok | modèle absent | `voice_engine` | VibeVoice / Inflect | `hf_transcribe` / `hf_tts` | Local · HF fallback |
| 21 | **Maison** | ✅ ok | — | `domotic` | — | — | **Jamais cloud** |

**Légende :** ✅ ok · 🟠 partial (local OK, 1 lacune) · 🟡 sim (démo sans matériel)

---

## Apps complétées par Spaces (5 + 2 opt-in)

```
┌─────────────┐     local first      ┌──────────────────┐
│  Fichiers   │ ──RAG OK───────────► │ rag_docs         │
│             │ ──OCR manquant────► │ hf_ocr → Baidu   │
└─────────────┘                      └──────────────────┘

┌─────────────┐     local first      ┌──────────────────┐
│  Vision     │ ──visages──────────► │ face_engine      │
│             │ ──scène/VQA───────► │ Mage-VL (HF)     │
└─────────────┘                      └──────────────────┘

┌─────────────┐     local first      ┌──────────────────┐
│  3D         │ ──STL simple───────► │ gaia_3d          │
│             │ ──mesh HQ─────────► │ TRELLIS.2 (HF)   │
└─────────────┘                      └──────────────────┘

┌─────────────┐     local first      ┌──────────────────┐
│  Voix       │ ──STT/TTS──────────► │ voice_engine     │
│             │ ──fallback─────────► │ VibeVoice/Inflect│
└─────────────┘                      └──────────────────┘

┌─────────────┐     local first      ┌──────────────────┐
│  Rêves      │ ──SD-Turbo─────────► │ image_gen        │
│             │ ──cloud opt-in─────► │ Z-Image (HF)     │
└─────────────┘                      └──────────────────┘
```

---

## Activation (Puissance)

### 1. `gaia.json`

```json
{
  "hf_spaces_enabled": true,
  "hf_token": "<votre HF_TOKEN>",
  "hf_spaces_allowlist": [
    "baidu/Unlimited-OCR",
    "microsoft/TRELLIS.2",
    "microsoft/Mage-VL",
    "microsoft/VibeVoice-ASR-BitNet",
    "owensong/Inflect-v2-Tiny-Local-TTS"
  ]
}
```

### 2. Hub MCP (optionnel)

[hf.co/settings/mcp](https://huggingface.co/settings/mcp) → ajouter les Spaces P1.

### 3. Vérifier la stack

```bat
python scripts/gaia_spaces_stack.py
python -c "from modules.hf_spaces_tools import gaia_os_stack; import json; print(json.dumps(gaia_os_stack(), indent=2, ensure_ascii=False))"
```

---

## Outils ToolRegistry / Terminal

| Outil | App | Space |
|-------|-----|-------|
| `hf_ocr` | Fichiers | baidu/Unlimited-OCR |
| `hf_mesh_3d` | 3D | microsoft/TRELLIS.2 |
| `hf_scene_describe` | Vision | microsoft/Mage-VL |
| `hf_transcribe` | Voix | microsoft/VibeVoice-ASR-BitNet |
| `hf_tts` | Voix | owensong/Inflect-v2-Tiny-Local-TTS |
| `hf_image_gen` | Rêves | selfit-camera/Omni-Image-Editor |
| `hf_image_edit` | Rêves | selfit-camera/Omni-Image-Editor |
| `hf_image_upscale` | Rêves | selfit-camera/Omni-Image-Editor |
| `hf_image_edit_fast` | Rêves | prithivMLmods/FireRed-Image-Edit-1.0-Fast (P3) |
| `gaia_os_stack` | Santé / Terminal | matrice 21 apps |
| `hf_spaces_status` | Santé | état allowlist |

---

## Ce que les Spaces ne complètent PAS

| Domaine | Pourquoi | Solution Gaia |
|---------|----------|---------------|
| Réseau Wi‑Fi/BT | Pas de Space | `network_devices` Windows |
| Courriel Graph | Données privées | `oauth_graph` local |
| Domotique | LAN only | `domotic` REST local |
| RuView ESP32 | Matériel | v1.2 firmware |
| Trust=0 confirm | Aucun Space | UI Gaia native |
| Cluster RJ45 | Infra | `Configure-Puissance.ps1` |

---

## Jalons L6 (rendre exécutable)

| # | Jalon | Apps impactées |
|---|-------|----------------|
| L6.1 | `gaia_os_stack()` | Toutes |
| L6.2 | Routage outils `hf_*` | Fichiers, Vision, 3D, Voix |
| L6.3 | Client Gradio API | OCR + Mage-VL |
| L6.4 | Chaîne OCR → `index_docs` | Fichiers |
| L6.5 | Trust=0 confirm upload cloud | Toutes hf_* |

---

## Liens

| Fichier | Rôle |
|---------|------|
| `config/hf_spaces_filters.json` | Stack 21 apps + bindings |
| `modules/hf_spaces_tools.py` | Outils Gaia |
| `modules/hf_spaces_bridge.py` | agents.md / MCP |
| `docs/HF-SPACES-AGENTS.md` | Détail Spaces trending |
| `FEUILLE-DE-ROUTE.md` | Tâche L6 |
