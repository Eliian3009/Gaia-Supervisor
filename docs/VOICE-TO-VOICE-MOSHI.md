# 🎙️ Modèle Voix-à-Voix : Kyutai Moshi pour Gaia-Opal

## Vue d'ensemble

**Moshi** est un modèle de voix-à-voix **full-duplex** développé par **Kyutai** (laboratoire français d'IA). Contrairement aux pipelines classiques (STT → LLM → TTS), Moshi génère de la parole **directement** en temps réel, sans passer par le texte.

## Caractéristiques techniques

| Spécification | Valeur |
|---------------|--------|
| **Type** | Speech-to-Speech (full-duplex) |
| **Paramètres** | 7.7B (Temporal Transformer) + Depth Transformer |
| **Latence théorique** | 160ms (80ms frame + 80ms delay) |
| **Latence pratique** | ~200ms sur GPU L4 |
| **Codec audio** | Mimi (24kHz → 12.5 Hz, 1.1 kbps) |
| **Inner monologue** | Prédit le texte de sa propre parole |
| **License** | CC-BY 4.0 (poids), MIT (Python), Apache (Rust) |
| **Langue** | **Bilingue FR/EN natif** (conçu à Paris) |

## Variantes

| Variante | Voix | Description |
|----------|------|-------------|
| **Moshiko** | Masculine | Fine-tuné sur voix synthétique masculine |
| **Moshika** | Féminine | Fine-tuné sur voix synthétique féminine |
| **Mimi** | — | Codec audio seul (réutilisable) |
| **Moshika-rag** | Féminine | Avec RAG (recherche documentaire) |

## Installation pour Gaia (RTX 4070 Ti, 12GB VRAM)

### Option 1 : PyTorch (Simple)

```bash
pip install moshi
python -m moshi.server --hf-repo "kyutai/moshiko-pytorch-bf16"
```

### Option 2 : Rust/Candle (Recommandé pour 12GB VRAM)

```bash
# 1. Installer Rust
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh

# 2. Cloner Moshi
git clone https://github.com/kyutai-labs/moshi.git
cd moshi/rust

# 3. Compiler avec CUDA
cargo build --features cuda --bin moshi-backend -r

# 4. Lancer le serveur (q8 pour 12GB VRAM)
./target/release/moshi-backend --config moshi-backend/config-q8.json standalone
```

### Option 3 : Docker (CUDA)

```bash
docker compose up
```

## Backends disponibles

| Backend | Formats | VRAM requise | Plateforme | Recommandation Gaia |
|---------|---------|--------------|------------|---------------------|
| **PyTorch** | bf16, q8 (exp) | 24GB+ (bf16) | Linux/Windows | ❌ Trop gros pour 12GB |
| **MLX** | q4, q8, bf16 | Variable | Mac/iPhone | ❌ Pas pour PC Windows |
| **Rust/Candle** | q8, bf16 | ~8GB (q8) | Linux/Windows/Mac | ✅ **Recommandé** |
| **Web UI** | Gradio | Server-side | Browser | ⚠️ Via serveur |

## Comparaison avec le pipeline classique

| Critère | Pipeline classique (Whisper→Ollama→Piper) | Moshi (Full-Duplex) |
|---------|-------------------------------------------|---------------------|
| **Latence** | 500-2000ms (STT + LLM + TTS) | 160-200ms |
| **Qualité** | ⭐⭐⭐⭐ (dépend des composants) | ⭐⭐⭐⭐⭐ (end-to-end) |
| **VRAM** | ~2-4GB (Whisper small + Piper) | ~8GB (q8) ou 24GB (bf16) |
| **Complexité** | Moyenne (3 composants) | Faible (1 modèle) |
| **Langue** | Multi (FR, EN, etc.) | **Bilingue FR/EN natif** |
| **Barge-in** | Manuel (VAD pendant TTS) | Natif (full-duplex) |
| **Streaming** | Oui (TTS streaming) | Oui (natif) |
| **Personnalisation** | Haute (choix de voix, modèles) | Faible (voix fixe) |
| **Offline** | ✅ 100% | ✅ 100% |

## Limitations pour Gaia

| Limitation | Impact | Solution |
|------------|--------|----------|
| **VRAM élevée** | 8GB+ pour q8 | RTX 4070 Ti (12GB) suffisant pour q8 |
| **Pas de personnalisation de voix** | Voix fixe (Moshiko/Moshika) | Utiliser le pipeline classique pour des voix personnalisées |
| **Pas de RAG intégré** | Pas de recherche documentaire | Utiliser Moshi-rag ou combiner avec le module RAG de Gaia |
| **Pas de support Windows officiel** | Installation manuelle | `pip install moshi` + serveur PyTorch |

## Recommandation pour Gaia

### Scénario 1 : Temps réel, latence minimale
> **Moshi (Rust/Candle q8)** — Latence 200ms, full-duplex, bilingue FR/EN, expérience naturelle

### Scénario 2 : Qualité maximale, voix personnalisable
> **Pipeline classique (Faster-Whisper + Ollama + Piper)** — Multi-langue, voix personnalisable

### Scénario 3 : Hybride (recommandé)
> **Moshi pour la conversation temps réel** (bilingue FR/EN) + **Pipeline classique pour les voix personnalisées**

## Références

- **GitHub** : https://github.com/kyutai-labs/moshi
- **HuggingFace** : https://huggingface.co/kyutai/moshiko-pytorch-bf16
- **Paper** : https://arxiv.org/abs/2410.00037
- **Demo** : https://moshi.chat
- **Fine-tuning** : https://github.com/kyutai-labs/moshi-finetune

## Skill associé

| Skill | Chemin |
|-------|--------|
| **gaia-voice-to-voice** | `skills/gaia/gaia-voice-to-voice/SKILL.md` |

---

*Document généré le 2026-10-18*  
*Statut : PRÊT POUR LES TESTS*