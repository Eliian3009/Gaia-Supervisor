# Benchmark modèles — Gaia-Opal v1.0_Final

**Date :** 2026-08-15 · **Environnement :** VM Linux CPU (15 Go RAM, **sans GPU**) · Ollama 0.32.13

> Les modèles Gaia cibles (`qwen3:14b` chat, `qwen3:8b` rapide) sont conçus pour un **Mini-PC Windows + RTX 4070 12 Go**. Les chiffres CPU ci-dessous servent de référence relative ; le bench qualité complet sur GPU reste à rejouer sur la machine cible.

---

## Modèles testés

| Modèle | Rôle Gaia (`gaia.json.example`) | Taille | Bench qualité (30 Q) | Bench débit |
|--------|----------------------------------|--------|----------------------|-------------|
| `qwen2.5:3b` | référence historique (roadmap) | 1.9 Go | ✅ **0.74** (30 Q) | 7.97 tok/s |
| `qwen3:8b` | `fast_model` | 5.2 Go | ⚠️ timeout CPU (30 s/Q) | 0.91 tok/s |
| `qwen3:14b` | `chat_model` (défaut UI) | — | ⏳ non testé (trop lourd CPU) | — |

---

## 1. Qualité — `core/eval_models` (30 questions fixes)

Jeu neutre : code Python, logique, français, norme Gaia, connaissances générales.  
`temperature=0.0` · `fallback=False` (Ollama local strict).

### `qwen2.5:3b` — bench complet

| Métrique | Valeur |
|----------|--------|
| **Score moyen** | **0.7417** |
| **Latence moyenne** | 6.3 s / question |
| **Tokens total** | 2 952 |

| Catégorie | Score |
|-----------|-------|
| Code | **1.00** |
| Logique | 0.83 |
| Français | 0.75 |
| Norme Gaia | 0.20 |
| Connaissances | 0.80 |

Rapport JSON : [`bench/eval_models_20260815_194256.json`](bench/eval_models_20260815_194256.json)  
Copie stable : [`bench/eval_models_latest.json`](bench/eval_models_latest.json)

### `qwen3:8b` — CPU (timeout 30 s)

Sur CPU, **toutes les questions dépassent 30 s** (mode thinking Qwen3). Score 0.0 sur sous-ensemble 6 Q — **non représentatif** du comportement GPU.

Test manuel 1 question (`log_01`, timeout 120 s) : réponse en **~55 s**, latence meta **55 043 ms**.

---

## 2. Débit — `scripts/bench/bench_quant.py` (Volume 24)

Seuils cible RTX 4070 : **≥ 20 tok/s**, VRAM **< 11 Go**.

| Modèle | 1er token | tok/s | RAM/VRAM | Verdict CPU |
|--------|-----------|-------|----------|-------------|
| `qwen2.5:3b` | 111 ms | **7.97** | 2.5 Go | trop lent |
| `qwen3:8b` | 934 ms | **0.91** | 6.0 Go | trop lent |

Rapports : [`logs/bench_quant_qwen25_3b.json`](logs/bench_quant_qwen25_3b.json) · [`logs/bench_quant_qwen3_8b.json`](logs/bench_quant_qwen3_8b.json)

---

## 3. Recommandations Gaia

| Profil | Modèle config | Usage |
|--------|---------------|-------|
| **Chat défaut** | `qwen3:14b` | Mini-PC GPU — bench à rejouer sur Windows |
| **Rapide** | `qwen3:8b` | Réponses courtes, autopilot léger |
| **Secours / CI** | `qwen2.5:3b` | Score 0.74, acceptable sur CPU pour tests |

### Rejouer sur Mini-PC (GPU)

```bat
ollama pull qwen3:14b
ollama pull qwen3:8b
set GAIA_BASE=D:\Gaia
set PYTHONPATH=.
python scripts\run_model_benchmark.py --models qwen3:14b qwen3:8b qwen2.5:3b
```

Bench qualité seul :

```bash
python3 -m core.eval_models qwen3:14b qwen3:8b
```

Bench débit seul :

```bash
python3 scripts/bench/bench_quant.py --model qwen3:14b --runs 3 --json bench_quant_qwen3_14b.json
```

---

## 4. Synthèse

| Verdict | Détail |
|---------|--------|
| ✅ **Pipeline bench OK** | `eval_models` + `bench_quant` + `run_model_benchmark.py` |
| ✅ **qwen2.5:3b** | 0.74 / 30 Q — baseline reproductible |
| ⚠️ **qwen3:8b CPU** | Inutilisable en prod sans GPU (thinking + <1 tok/s) |
| ⏳ **qwen3:14b** | Bench qualité + débit **à faire sur RTX 4070** avant publication |
