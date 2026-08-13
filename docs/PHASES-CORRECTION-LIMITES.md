# Phases de correction des limites — Gaia-Opal

*Plan d'exécution · v1.2 → v2.5 · orchestré par `scripts/phase_correction_runner.py`*

---

## Lancer tout en une commande

```bat
Lancer-Phase-Correction.bat
```

Ou :

```bat
python scripts\phase_correction_runner.py --all --screenshots
```

Rapport généré : `PHASE-CORRECTION-latest.md`  
Captures : `docs/validation/screenshots/`

---

## Vue d'ensemble

| Phase | Version | Durée | Agent | Limites ciblées |
|-------|---------|-------|-------|-----------------|
| **0** | v1.2.1 | ~4 sem | `stabilisation` | Tests, MSI, doc, compagnon vivant |
| **1** | v1.3 | ~8 sem | `materiel` | Wi-Fi/BT réel, cluster, caméra, RuView |
| **2** | v2.0-L6 | ~8 sem | `hf_spaces` | OCR, images HD, voix, 3D mesh (opt-in) |
| **3** | v2.0–2.1 | ~12 sem | `llm_memoire` | LiteLLM, Qdrant, Task Canvas, mémoire L0–L3 |
| **4** | v2.2 | ~12 sem | `compagnon` | Vidéo, mobile, personnages, roleplay |
| **5** | v2.5 | ~16 sem | `entreprise` | SSO, calendrier, ITSM, DLP, multi-postes |

---

## Phase 0 — Stabilisation (v1.2.1)

| # | Tâche | Limite | Correction |
|---|-------|--------|------------|
| 0.1 | Tests GUI 21/21 | Modules non validés | `pytest tests/test_modules_validation.py` |
| 0.2 | Benchmark 24/24 | Qualité incertaine | `scripts/benchmark_loop.py` |
| 0.3 | MSI + bureau | Install complexe | `BUILD-AND-INSTALL.md` |
| 0.4 | OAuth Graph | Mail non configuré | `tests/test_oauth_skeleton.py` |
| 0.5 | Doc limites | Utilisateur perdu | Ce fichier + `docs/COMPAGNON-VIVANT.md` |
| 0.6 | Compagnon vivant | UX froide | `core/companion_vibes.py` + ambiances UI |

**Gate :** tag `v1.2.1-opal` · 0 FAIL benchmark · captures 21 modules OK

---

## Phase 1 — Réel & matériel (v1.3)

| # | Tâche | Limite | Correction |
|---|-------|--------|------------|
| 1.1 | Wi-Fi/BT Windows | BT simulation | Backend `netsh` réel |
| 1.2 | Cluster RJ45 | 1 seul PC | Puissance ↔ Mini-PC |
| 1.3 | Caméra live | Vision absente | USB + failover Ollama |
| 1.4 | ESP32 RuView | Sense SIM | Firmware + docker-demo |
| 1.5 | Multi-caméra | 1 caméra | M5 matériel |
| 1.6 | Deploy terrain | Deploy SIM | SSH Openship réel |
| 1.7 | Undo agenda | Pas d'undo | Historique CRUD |

**Gate :** `tests/test_network_bt_sim.py` · `test_integrations_smoke.py` PASS

---

## Phase 2 — Cloud opt-in (v2.0 · L6)

| # | Tâche | Limite | Correction |
|---|-------|--------|------------|
| 2.1 | `gaia_os_stack()` | HF partiel | Routage `hf_*` |
| 2.2 | OCR → index | OCR manuel | Chaîne auto L6.4 |
| 2.3 | Image/Édit HF | Qualité basse | Omni-Image-Editor |
| 2.4 | Mage-VL | Vision basique | Scène caméra cloud opt-in |
| 2.5 | VibeVoice STT | STT faible | HF transcription |
| 2.6 | TRELLIS mesh | STL simple | Mesh 3D cloud opt-in |
| 2.7 | Confirm upload | Cloud sans garde-fou | Dialogue Trust=0 |

**Règle :** mail · réseau · domotique = **jamais cloud**

**Gate :** `tests/test_hf_spaces_*.py` · `scripts/gaia_spaces_stack.py` PASS

---

## Phase 3 — LLM & mémoire (v2.0–2.1)

| # | Tâche | Limite | Correction |
|---|-------|--------|------------|
| 3.1 | LiteLLM | 1 modèle Ollama | Routage multi-modèles |
| 3.2 | LocalAI | GPU sous-utilisé | Image/audio Puissance |
| 3.3 | Qdrant | RAG limité | Index vectoriel |
| 3.4 | DSPy | Réponses incohérentes | Prompts structurés |
| 3.5 | Task Canvas | Contexte tronqué | Mémoire court terme |
| 3.6 | L0–L3 | Pas mémoire longue | `memory_store` + profils |
| 3.7 | Skills sandbox | Lecture seule | Exécution contrôlée |

**Gate :** `tests/test_v2_skeleton.py` · `tests/test_task_canvas.py` PASS

---

## Phase 4 — Compagnon vivant (v2.2)

| # | Tâche | Limite | Correction |
|---|-------|--------|------------|
| 4.1 | Vidéo courte | Pas vidéo IA | LocalAI SVD |
| 4.2 | Bibliothèque persos | Pas Character.AI | Import/export SKILL |
| 4.3 | Voix continue | Appels coupés | Session TTS stable |
| 4.4 | App mobile | Pas mobile | PWA compagnon |
| 4.5 | Notifications | Pas alertes | ntfy / Tailscale |
| 4.6 | Roleplay persistant | Éphémère | Scénarios sauvegardés |

**Gate :** `tests/test_companion_vibes.py` · captures ambiances OK

---

## Phase 5 — Entreprise (v2.5)

| # | Tâche | Limite | Correction |
|---|-------|--------|------------|
| 5.1 | SSO Entra ID | Pas SSO | OIDC |
| 5.2 | RBAC | Poste local | Multi-utilisateur |
| 5.3 | Calendrier cloud | Agenda isolé | Graph/Google sync |
| 5.4 | DLP mail | Pas DLP | Politique externe |
| 5.5 | ITSM | Pas ticketing | Webhooks |
| 5.6 | GitHub write | Lecture seule | Auth + PR |
| 5.7 | ACL RAG | Index global | Par dossier/équipe |

**Gate :** déploiement 10 postes · audit centralisé

---

## Matrice limite → phase

| Limite | Phase |
|--------|-------|
| Wi-Fi/BT simulation | 1 |
| Sense RuView SIM | 1 |
| Deploy SIM | 1 |
| OCR / images HD | 2 |
| STT/TTS faible | 2 + 3 |
| Chat qualité | 3 |
| Mémoire courte | 3 |
| Vidéo IA | 4 |
| App mobile | 4 |
| SSO / RBAC | 5 |

---

## Agents (`core/phase_correction_agents.py`)

| Agent | Rôle |
|-------|------|
| `stabilisation` | Review + benchmark + validation GUI |
| `materiel` | Réseau, intégrations, bridges réels |
| `hf_spaces` | Stack HF opt-in |
| `llm_memoire` | v2 skeleton, task canvas, skills |
| `compagnon` | Ambiances, captures mode simple |
| `entreprise` | OAuth, Trust, sécurité |

Chaque agent exécute des **steps** : `review` · `benchmark` · `pytest` · `script` · `screenshot`

---

## Validation modules (21)

| Fichier | Rôle |
|---------|------|
| `core/module_validation.py` | Contrats UI par module |
| `tests/test_modules_validation.py` | Tests pytest + tool smoke |
| `scripts/capture_all_modules_screenshots.py` | 1 PNG par module |

---

## Liens

| Fichier | Rôle |
|---------|------|
| `FEUILLE-DE-ROUTE.md` | Roadmap globale |
| `docs/COMPAGNON-VIVANT.md` | Ambiances marché → Gaia |
| `docs/presentation/trust_by_module.json` | Limites + alternatives |
| `scripts/audience_content.py` | Limites PDF famille/entreprise |
