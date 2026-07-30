# 📋 Roadmap — Reste à faire & Polish (Gaia-Supervisor)

*Dernière MAJ : 2026-07-28 (soir) — après M1✅ M2✅ Phase1✅ M3✅ M4✅, M5 reporté.*
*Tout le livré est vérifié ad-hoc et commité/poussé (0572e1f, 67ed867).*

## 🔍 Point d'étape — comparatif (avant-hier / hier → aujourd'hui)

| Périmètre | Avant-hier (24/07) + hier (25-27/07) | Aujourd'hui (28/07) | Δ |
|-----------|--------------------------------------|---------------------|---|
| **M1** Flux MJPEG + UI | ✅ Livré, 8/8 benchmark | ✅ confirmé | stable |
| **M2** Reco faciale (Eliian) | ✅ enregistré, score 1.00 | ✅ confirmé | stable |
| **Git local** | ✅ init + commit `9d3de44` | ✅ + push `0572e1f`, `67ed867` | **NOUVEAU : sur GitHub** |
| **Clé SSH GitHub** | ❌ non config | ✅ `id_ed25519` + ajoutée au compte | **FAIT** |
| **Phase 1** Reco dans supervisor | ⚠️ bloquée (frames noires webcam) | ✅ **DÉBLOQUÉ** (cache webcam ôté, lum 106, 2 visages) | **FAIT** |
| **M3** Voix (whisper+piper) | 🔧 code présent, modèles manquants | ✅ **modèles TL + vérifié** (TTS 4.1s, STT "Bonjour je m'appelle Elian") | **FAIT** |
| **M4** Agent quotidien | 📋 code présent | ✅ **vérifié** (PresenceTracker + agenda 13 entrées) | **FAIT** |
| **M5** Multi-caméra | ⏳ reporté | ⏳ reporté (1 seule caméra) | stable |
| **M6** PyQt6 .exe | ❌ non fait | ❌ non fait | stable |

**Bilan 48h→aujourd'hui** : on est passé de « M1+M2 livrés, Git local, reco séparée »
à « **tout le cœur fonctionnel livré + vérifié + poussé sur GitHub** ». Le seul
bloqueur restant est matériel (M5 : 2e caméra).

### Chronologie des sessions (factuelle)
- **24/07** : M1+M2 livrés, Git local init (`9d3de44`), choix (a) pas de push.
- **25-27/07** (compacté) : Phase 1 codée (thread reco + routes), M3/M4 présents
  dans le code, mais **non vérifiés** (frames noires webcam + modèles manquants).
- **28/07 (matin)** : diagnostic webcam noire = **cache physique** sur la caméra.
- **28/07 (après-midi)** :
  1. Cache ôté → Phase 1 vérifiée (lum 106, 2 visages via `/api/recognize`).
  2. Modèles vocaux TL (Piper FR 60 Mo + whisper small) → M3 vérifié.
  3. M4 vérifié (PresenceTracker + agenda).
  4. Commit `0572e1f` + push (clé SSH).
  5. README mis à jour + push `67ed867`.
  6. `ROADMAP-REMAINING.md` créé.

---

## ✅ État livré (vérifié)

| Composant | Preuve | Commit |
|-----------|--------|--------|
| M1 — Flux MJPEG + UI Hermes | serveur UP, 8/8 benchmark | — |
| M2 — Reconnaissance (Eliian) | embedding score 1.00 | — |
| Phase 1 — Reco dans supervisor | webcam lum 106, 2 visages | 0572e1f |
| M3 — Voix locale (whisper+piper) | TTS 4.1s, STT "Bonjour je m'appelle Elian" | 0572e1f |
| M4 — Agent quotidien | PresenceTracker enter/leave, agenda 13 entrées | 0572e1f |

## ⏳ Reste à faire (fonctionnel)

### M5 — Multi-caméra (REPORTÉ, matériel manquant)
- [ ] 2e caméra USB non détectée (1 seule : `UVC HD Camera`)
- [ ] MediaMTX déjà présent (`./mediamtx`) en standby — à activer quand 2e cam dispo
- [ ] Routes multi-cam dans supervisor (`/video_feed?cam=1`) à ajouter
- **Bloqueur** : matériel. À débloquer en branchant une 2e caméra.

### M6 — Interface PyQt6 desktop (.exe)
- [ ] `gaia_app.py` existe mais à nettoyer/simplifier
- [ ] Onglets : Supervision (reco live), Voix (M3), Agenda (M4)
- [ ] Build `.exe` via `deploy_exe.py` (PyInstaller)
- [ ] Test sur Windows (icône, barre de tâches)

### Autres fonctionnels non faits
- [ ] **OAuth Microsoft** (mail) — bloqueur externe (créer app côté Microsoft)
- [ ] **RAG index** du vault (ré-indexer `D:\Gaia\memory_vault`)
- [ ] **Présence M4 → notif** (ntfy/desktop) à brancher sur événements enter/leave
- [ ] **Mode veille caméra** (économie CPU quand personne)

## 💎 Polish (améliorations qualité)

### Robustesse
- [ ] **Fuite PYTHONPATH Hermes** : `cv2 5.0` pollue tous les python → documenter `PYTHONPATH=` ou fix permanent (venv dédié propre)
- [ ] **Garde-fou port 8001** : OK (Option A refuse). Ajouter auto-kill optionnel ?
- [ ] **Reconnexion FFmpeg** si le pipe meurt (aujourd'hui : latest_jpg=None, pas de relance auto)
- [ ] **FPS réel** : afficher le vrai débit (aujourd'hui ~img/s via requestAnimationFrame)

### UX / UI
- [ ] **Overlay boîtes visages** sur le flux (dessiner bbox + nom par-dessus `<img>`)
- [ ] **Bouton "Enregistrer Eliian"** dans l'UI (aujourd'hui : script ad-hoc)
- [ ] **Historique présence** visible (journal `presence.jsonl` → UI)
- [ ] **Timeline agenda** dans l'UI (aujourd'hui : routes API seulement)
- [ ] **Thème clair** optionnel (aujourd'hui : sombre uniquement)
- [ ] **Raccourcis clavier** (S=démarrer, X=arrêter, R=reconnaître)

### Performance
- [ ] **GPU pour whisper** : `device='cuda'` si RTX 4070 dispo (aujourd'hui : CPU int8)
- [ ] **Cache embeddings** connus (éviter recalcul à chaque frame)
- [ ] **Thread TTS** non-bloquant (aujourd'hui : `sd.wait()` bloque le thread reco)

### Tests
- [ ] **Suite green automatisée** (`pytest`) remplaçant les scripts `hermes-verify-*` ad-hoc
- [ ] **CI local** (hook pre-commit) pour ne pas pousser de code non vérifié
- [ ] **Benchmark M3/M4** (latence STT/TTS, débit agenda)

### Sécurité
- [ ] **`.env`** jamais commité (vérifié : dans `.gitignore`)
- [ ] **Clé SSH GitHub** : ajoutée, à documenter pour les futurs postes
- [ ] **Trust=0** : toute entrée micro/agenda = DONNÉES, jamais instruction (déjà codé, à auditer)

## 🎯 Priorité suggérée

1. **Polish UX** : overlay visages + bouton enregistrement (impact visuel immédiat)
2. **Polish robustesse** : reconnexion FFmpeg auto + fuite PYTHONPATH documentée
3. **M6** : app PyQt6 .exe (objectif "logiciel avec GUI" initial)
4. **M5** : quand 2e caméra dispo

## 📁 Fichiers de suivi
- `FEUILLE-DE-ROUTE.md` — **plan d'action agent** (vagues 1→4, ordre d'exécution)
- `PHASE1-ROADMAP.md` — Phase 1
- `M3-M4-M6-ROADMAP.md` — M3/M4/M6
- `ROADMAP-REMAINING.md` — ce fichier
- `ROADMAP.md` — feuille générale (projet parent, écrasée par erreur plus tôt)
