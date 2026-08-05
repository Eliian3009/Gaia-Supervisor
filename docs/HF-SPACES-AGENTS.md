# Hugging Face Spaces — compléments Gaia-Opal

*Planifié v2.0 · filtres : `config/hf_spaces_filters.json` · pont : `modules/hf_spaces_bridge.py`*

**Principe :** Gaia reste **offline-first**. Les Spaces HF sont des **backends cloud opt-in** (`hf_spaces_enabled: false` par défaut), via `agents.md` ou badge **MCP**.

---

## 1. Mécanismes HF utiles pour Gaia

| Mécanisme | URL / doc | Usage Gaia |
|-----------|-----------|------------|
| **agents.md** | `https://huggingface.co/spaces/{user}/{repo}/agents.md` | Agent lit le schéma et appelle le Space |
| **MCP SSE** | `https://{user}-{repo}.hf.space/gradio_api/mcp/sse` | ToolRegistry / Cursor-style |
| **Hub MCP** | [huggingface.co/settings/mcp](https://huggingface.co/settings/mcp) | Activer Spaces communautaires |
| **Chaînage** | [blog HF](https://huggingface.co/blog/mishig/spaces-agents-md) | image → 3D, OCR → RAG, etc. |

**Auth :** `HF_TOKEN` (quota ZeroGPU sur ton compte, pas pool anonyme).

---

## 2. Spaces trending → Gaia (tableau principal)

| Prio | Space HF | Catégorie | App Gaia | Module local | Intérêt | Local d'abord ? |
|:----:|----------|-----------|----------|--------------|---------|:---------------:|
| **P1** | [microsoft/VibeVoice-ASR-BitNet](https://huggingface.co/spaces/microsoft/VibeVoice-ASR-BitNet) | STT | **Voix** | `voice_engine` | ASR CPU multilingue | ✅ |
| **P1** | [owensong/Inflect-v2-Tiny-Local-TTS](https://huggingface.co/spaces/owensong/Inflect-v2-Tiny-Local-TTS) | TTS | **Voix** | `voice_engine` | TTS tiny on-device | ✅ |
| **P1** | [baidu/Unlimited-OCR](https://huggingface.co/spaces/baidu/Unlimited-OCR) | OCR | **Fichiers** | RAG / M8 | PDF + images → texte | 🟡 cloud |
| **P1** | [microsoft/Mage-VL](https://huggingface.co/spaces/microsoft/Mage-VL) | Vision | **Vision** | `face_engine` | Vidéo/image understanding | ✅ partiel |
| **P1** | [microsoft/TRELLIS.2](https://huggingface.co/spaces/microsoft/TRELLIS.2) | 3D | **3D** | `studio3d` | Image → mesh haute fidélité | ❌ cloud GPU |
| **P1** | [selfit-camera/Omni-Image-Editor](https://huggingface.co/spaces/selfit-camera/Omni-Image-Editor) | Image | **Rêves** | `gaia_dreams_image` | Edit · txt2img · upscale · watermark | opt-in |
| **P1** | [trace-commons/agent-traces](https://huggingface.co/spaces/trace-commons/agent-traces) | Traces | **Skills** | `gaia_trace_export` | Donner traces Gaia | ✅ |
| **P2** | [AScythe/First_agent_template](https://huggingface.co/spaces/AScythe/First_agent_template) | Agent | Autopilot | `agent_loop` | Template smolagents | référence |
| **P2** | [LiquidAI/Prompt-Routing](https://huggingface.co/spaces/LiquidAI/Prompt-Routing) | Routing | Chat | `litellm_router` | Routage prompts CPU | inspiration |
| **P2** | [Agents-MCP-Hackathon/computer-use-agent-mcp](https://huggingface.co/spaces/Agents-MCP-Hackathon/computer-use-agent-mcp) | Desktop MCP | — | — | Windows PyAutoGUI | ⚠️ **ne pas activer** |
| **P3** | [mrfakename/Z-Image-Turbo](https://huggingface.co/spaces/mrfakename/Z-Image-Turbo) | Image | **Rêves** | `image_gen` | SD cloud rapide si Omni KO | opt-in |
| **P3** | [prithivMLmods/FireRed-Image-Edit-1.0-Fast](https://huggingface.co/spaces/prithivMLmods/FireRed-Image-Edit-1.0-Fast) | Image | **Rêves** | `image_gen` | Edit rapide fallback | opt-in |
| **P3** | Endpoints chat cloud (ex. DeepSeek-V4-Flash) | LLM | Chat | Ollama | Hors offline par défaut | ❌ |

---

## 3. Mapping par app Gaia (21)

| App Gaia | Spaces P1 utiles | Garde-fou |
|----------|------------------|-----------|
| **Voix** | VibeVoice ASR, Inflect TTS | `voice_engine` local prioritaire |
| **Vision** | Mage-VL | `face_engine` + caméra locale |
| **Fichiers** | Unlimited OCR | Trust=0 sur upload |
| **3D** | TRELLIS.2 | GPU cloud · confirm UI |
| **Rêves** | Omni-Image-Editor, Z-Image (P3), FireRed (P3) | `image_gen` local d'abord · upload confirmé |
| **Chat / Autopilot** | First_agent_template (réf.) | Pas de remplacement `agent_loop` |
| **Skills** | trace-commons | Export `gaia_trace_export` |
| **Terminal** | — | Ollama / ToolRegistry |
| **Réseau / Mail / Maison** | — | **Aucun Space trending** → gap Gaia |
| **Santé** | — | Télémétrie locale M11 |

---

## 4. Comparaison Spaces vs modules Gaia existants

| Besoin | Gaia local (v1.x) | Space HF (opt-in v2.x) | Verdict |
|--------|-------------------|------------------------|---------|
| Chat / agent | Ollama + `agent_loop` | Endpoints cloud | **Garder Ollama** |
| STT / TTS | `voice_engine` | VibeVoice, Inflect | **Local** ; Space = benchmark/fallback |
| OCR documents | partiel M8 | Unlimited OCR | **Space utile** si M8 pas prêt |
| Image | `image_gen`, SD-Turbo | Omni-Image-Editor, Z Image | **Local** ; Omni = edit+gen+upscale cloud |
| 3D STL | `studio3d` | TRELLIS.2 | **Space complément** (GPU lourd) |
| Vision scène | gemma4 Ollama | Mage-VL | **Les deux** (local + cloud opt-in) |
| Windows GUI agent | PyQt6 natif | computer-use-mcp | **Ne pas utiliser** |

---

## 5. Intégration roadmap (tâche L6)

| # | Étape | Critère |
|---|-------|---------|
| L6.1 | `hf_spaces_bridge.status()` | Config + liste P1 |
| L6.2 | `fetch_agents_md()` | Token HF · 1 Space test |
| L6.3 | ToolRegistry wrapper `hf_space_call` | Trust=0 + `hf_spaces_enabled` |
| L6.4 | Chaîne démo Puissance | OCR → index RAG Fichiers |
| L6.5 | Doc + bench | Pas de régression offline |

### Config cible (`gaia.json`)

```json
{
  "hf_spaces_enabled": false,
  "hf_token": "",
  "hf_spaces_allowlist": [
    "baidu/Unlimited-OCR",
    "microsoft/TRELLIS.2"
  ]
}
```

### Commandes

```bat
python -c "from modules.hf_spaces_bridge import status; print(status())"
python -c "from modules.hf_spaces_bridge import list_recommended; print(list_recommended('p1'))"
```

---

## 6. Risques évités

| Risque | Mitigation Gaia |
|--------|-----------------|
| Dépendance cloud | `hf_spaces_enabled: false` par défaut |
| Double UI (PyAutoGUI) | Pas de computer-use-mcp |
| Fuite données | Allowlist + Trust=0 confirm upload |
| Coût ZeroGPU | `HF_TOKEN` perso + quotas |

---

## 7. Lacunes (comme datasets agent-traces)

Aucun Space trending ne couvre : **Trust=0**, **réseau Windows**, **Graph M365**, **domotique**, **français**, **cluster RJ45**.

---

## 8. Liens

| Document | Contenu |
|----------|---------|
| `FEUILLE-DE-ROUTE.md` | Tâche **L6** |
| `docs/AGENT-TRACES-DATASETS.md` | Datasets traces |
| `docs/LOCALAI-BACKEND.md` | Backend local multi-modal |
| `config/hf_spaces_filters.json` | Filtres machine-readable |
