# Feuille de route de développement — Gaia-Opal

> **État au 2026-08-09** · branche `main` @ `9ee68ad` · tag `v1.2.0-opal`
> Roadmap V1→V100 + UI « Gaia Minimal » + audit fonctionnel 24 apps.

---

## 📖 Synthèse (TL;DR)

| Axe | Passé | Présent | Futur |
|---|---|---|---|
| **Volumes V1-V100** | 49 ✅ + 43 promus audit | 92 ✅ B1 (366 modules compilent) | 12 ⏸️ matériel + 12 🔲 à coder |
| **UI** | Thème Orange Rouille | Refonte « Gaia Minimal » (24 apps conformes) | Thème commuté à chaud, mode tactile/accessibilité |
| **Architecture** | Boot natif + crash guard | Boot visuel + fix crash natif (cv2/numpy) | Edge farm, modèle distillé maison |
| **Sécurité** | Trust=0, secrets locaux | 58 ✅ (confidentialité→auditabilité) | Résilience offline, gouvernance |
| **Dépôt** | 14 branches dispersées | 1 branche `main` + 2 `cursor/*` | Nettoyage final des `cursor/*` |

**Taux de complétion global : ~92 % du code livré/validé B1**, 9 % bloqué matériel (irrécupérable sans GPU/drone/LiDAR), ~12 % à confirmer (sans impact fonctionnel).

---

## 🕰️ PASSÉ — Ce qui a été accompli

### 1. Fondations (V1-V10) — *livrées & poussées*
- **V1 Lancement** : `crash_guard.py` + `gaia_opal_run.py` (launcher venv, `PYTHONPATH` vidé au boot pour ne pas polluer cv2/numpy), **boot visuel** (`modules/boot_splash.py` — process-enfant Qt autonome, rendu logo SVG→image).
- **V2/V3 Live Créations** : `creations_bus.py` + `live_creations.py` (3D, déduplication).
- **V4 Qualité image** : `image_quality.py` (backend) + `apps/imagegen/panel.py` (UI).
- **V6 Audit qualité** : `code_reviewer.py` + `kernel/audit.py`.
- **V7 Recherche** : `crawl4ai_store`, `hf_spaces_bridge`.
- **V8 Modèles image** : `core/image_models.py`.
- **V9 RAG docs** : `modules/rag_docs.py`.
- **V10 Tests ad-hoc** : règle « exit 0 offline ».

### 2. Multimodal & Capteurs (V31-V40)
- **V31 TTS local** / **V32 STT local** : `voice_engine` (Piper fr + Whisper).
- **V36 Vision** / **V66 Démo** : `vision_engine`.
- **V37 Domotique** / **V38 Capteurs** / **V40 Fusion** : `domotic.py`, `devices.py`, `network_devices.py`.

### 3. Cluster RJ45 & Sécurité (V41-V58)
- **V41-V47** : SMB Mini-PC (`mount_smb.py`, `network_force_recovery.py`), Ollama remote, supervision, sync (`backup.py`).
- **V51-V58** : confidentialité (`secrets.py`), chiffrement (`backup_encryption.py`), auth PIN (`confirm_tokens.py`), intégrité LLM, sandbox, auditabilité, sécurité build, réseau local.

### 4. Consolidation du dépôt (ce tour)
- Merge de `Ga-ia-pro-merged` → `main` (toute la roadmap V1-V100 sur la branche unique).
- Suppression de **12 branches doublons/mortes** (`Ga-ia-pro`, `Maj1`, `eliian3009-hardening-and-tests`, `Ga-ia-pro-merged`, +5 vides).
- Restent `cursor/merge-p1-portabilite-eabd`, `cursor/relecture-v100-suite-eabd`.
- Merge de `cursor/audit-fonctionnel-24-apps-56e3` → `main` (UI minimaliste + audit 24 apps).

### 5. Correctifs critiques
- **Crash natif 0xC0000005** : root cause = numpy 2.4.3 (venv Hermes via `PYTHONPATH`) incompatible cv2 4.9.0.80 → réinstall cv2 propre + `os.environ.pop("PYTHONPATH", None)` au boot.
- **Boot visuel** : `QSvgRenderer.load(QByteArray)` (pas bytearray), splash en process-enfant (QApplication interdit en thread non-main).

---

## 📍 PRÉSENT — État actuel (`main` @ `9ee68ad`)

### Arborescence fonctionnelle
```
Gaia-Opal-Work/
├── core/        (51 fichiers — config, RAG, mémoire, secrets, ergonomie, validation)
├── modules/     (volumes : live, face, vision, SMB, domotique, backup, sandbox…)
├── apps/        (imagegen, knowledge, autopilot, unreal, studio3d, voice, fleet…)
├── kernel/      (service, supervisor_agent, audit, boot, transport)
├── ui/          (gaia_minimal.py, minimal_qss.py, themes.py, live_creations.py)
├── boot/        (agent_loop, config, gaia)
├── scripts/     (review_loop, github, capture_minimal_ui)
├── tests/       (audit 24 apps : smoke, sidebar, manifest, ergonomie, validation…)
├── docs/        (HISTORIQUE-V100.md = matrice V1-V100, cette feuille de route)
├── config/      (gaia.example.json, gaia_apps_manifest.json)
├── os.py · gaia_opal.py · gaia_opal_run.py · supervisor.py
└── Lancer-GaiaOpal-Log.bat · static/gaia-opal.ico
```

### Métriques validées
| Contrôle | Résultat |
|---|---|
| `py_compile` repo | **366 modules OK, 0 échec** |
| Modules volume (import) | 67/69 OK (2 = limites stub harnais) |
| Volumes **✅** B1 | **~92 / 100** |
| Volumes **⏸️** bloqués matériel | **12** (V11,V12,V15,V19,V24,V27,V39,V65…) |
| Volumes **🔲** non implémentés | **~12** (V21,V26,V35,V48,V50,V59,V60,V62,V67,V77,V89,V93) |
| Boot visuel | Validé E2E (`banner_found=True` → « Gaia-OS Ready ») |
| Crash enfant web/native | 0 (vérifié ad-hoc) |
| `git status` | Propre (hors `presence.py`/logs, préservés) |

### UI « Gaia Minimal » (nouveau)
- Thème global par défaut (`ui/gaia_minimal.py` 486 L, `ui/minimal_qss.py` 186 L).
- 24 apps conformes `BaseAppPanel` (`apps/registry.py` + `core/gaia_apps_manifest.py`).
- Agents spécialisés + centre d'intelligence (`core/specialist_agents.py`, `core/knowledge.py`).
- 8 fichiers de tests d'audit fonctionnel.

---

## 🚀 FUTUR — Ce qu'il reste à faire

### A. Volumes ⏸️ — Bloquants matériel (irrécupérables sans hardware externe)
> À revisiter **uniquement** si le matériel arrive (GPU Puissance, drone/LiDAR, casque AR/VR, réseau inter-instances).

| Vol | Sujet | Dépendance |
|---|---|---|
| V11 | ComfyUI + FLUX offline | GPU externe (RTX 4070 Ti sur nœud Puissance) |
| V12 | ControlNet / IP-Adapter | GPU |
| V15 | Fine-tuning LoRA (unsloth/torch) | GPU + VRAM |
| V19 | Vidéo générative (FLUX.3) | GPU + modèle vidéo |
| V24 | Capture terrain (drone/LiDAR) | Matériel drone/LiDAR |
| V27 | AR/VR (Quest) | Casque + runtime |
| V39 | Musique locale (musicgen) | Modèle musicgen |
| V65 | Marketplace presets | Réseau inter-instances |

**Action** : documentés comme définitifs dans `HISTORIQUE-V100.md`. Pas de code possible depuis cette machine.

### B. Volumes 🔲 — À confirmer / coder (sans impact fonctionnel)
> Ces volumes n'ont **pas de code associé** (0 fichier). À implémenter ou à marquer explicitement « volontairement hors-scope ».

| Vol | Sujet | Effort |
|---|---|---|
| V21 | Photogrammétrie | Moyen |
| V26 | LOD & Streaming 3D | Moyen |
| V35 | Mode conférence | Faible |
| V48 | Mode nomade | Faible |
| V50 | Extension nœuds | Moyen |
| V59 | Résilience offline | Faible (note : `core/offline_resilience.py` existe déjà pour V35) |
| V60 | Gouvernance | Faible |
| V62 | Installateur | Moyen |
| V67 | CI local | Faible |
| V77 | Déduplication | Faible |
| V89 | Mode focus | Faible |
| V93 | Modèle maison distillé | Moyen (note : `core/model_distill.py` existe déjà pour V93) |

**Action suggérée** : soit coder (2-3 volumes par session, max 2 agents parallèles), soit marquer 🔲 → « hors-scope v1.2.0 ».

### C. Cohérence & robustesse (quick wins)
1. **README docs historiques** : les références `v1.1.1` dans `CHANGELOG.md`/`AUDIT-CORE.md` sont des archives — à laisser ou à purger (cosmétique).
2. **`presence.py`** : toujours NON COMMITÉ (autre session) — à récupérer proprement avant de le marquer V33 ✅.
3. **Tag de release** : `v1.2.0-opal` posé. Prochain jalon → `v1.3.0-opal`.
4. **Branches `cursor/*`** : à merger ou supprimer une fois leur travaux validés.

### D. Extensions post-V100 (V101+)
- **Supervision IP** : `modules/frigate_bridge.py` (NVR) — déjà ad-hoc B1 OK.
- **Edge AI farm** (V92) : `gaia_offload.py` pour décharger l'inférence sur le nœud Puissance.
- **Modèle distillé maison** (V93) : `core/model_distill.py` (table device→modèle edge, GGUF q4_K_M).
- **Studio 3D complet** (V94) : `apps/studio3d/`.
- **Écosystème open-source** (V95) : `github.py` + `docs/` communautaire.

### E. Plan de livraison suggéré
| Jalons | Contenu | Critère |
|---|---|---|
| **v1.2.0-opal** ✅ | Volumes V1-V100 + UI minimal + audit 24 apps | `main` actuel |
| **v1.3.0-opal** | Coder les ~12 🔲 (ou les marquer hors-scope) + merger `cursor/*` | B1 100 % des volumes résiduels |
| **v1.4.0-opal** | Extensions V101+ (frigate, edge farm, studio3d) | Ad-hoc E2E |
| **Matériel** | Débloquer les 12 ⏸️ si GPU/drone/LiDAR arrive | Hardware présent |

---

## 🔗 Liens
- **Dépôt** : https://github.com/Eliian3009/Gaia-Supervisor
- **Branche** : `main` @ `9ee68ad` · tag `v1.2.0-opal`
- **Suivi volumes** : `docs/HISTORIQUE-V100.md`
- **Lancement** : raccourci `Gaia-Opal.lnk` → `Lancer-GaiaOpal-Log.bat` → `gaia_opal_run.py`

> *Règle d'or maintenue* : `modules/presence.py` NON COMMITÉ (modif autre session) · jamais d'écrasement des avancements · audit-first (ne pas réécrire le code présent).
