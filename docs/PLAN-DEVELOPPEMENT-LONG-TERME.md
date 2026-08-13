# Plan de développement long terme — Gaia-Opal (post-V100)

> **Contexte** : `v1.2.0-opal` livré (roadmap V1-V100 ~92% validé B1). Ce document cadre la
> trajectoire **après** V100 : edge farm distribuée, modèle maison, multi-nœuds, résilience,
> et écosystème open-source. Il s'appuie sur l'infra validée cette session :
> - Ollama local `10.0.0.1:11434` (15 modèles, RTX 4070 Ti) ✅
> - MarkItDown + RAG `rag_docs` (docx/pptx/xlsx via MarkItDown) ✅
> - Mini-PC tête `10.0.0.2` (config `config/gaia.minipc.json` prête) ✅
> - Qdrant `127.0.0.1:6333` (conteneur `gaia-qdrant`, volume persistant) ✅
>
> **Règle d'or** : jamais d'écrasement des avancements · audit-first · pas de chemin/port/IP en dur
> (tout via `gc.cfg` + `GAIA_BASE`). Les jalons sont livrés par incréments testés (ad-hoc E2E, exit 0).

---

## 🎯 Vision long terme (3 horizons)

| Horizon | Horizon 1 (v1.3–v1.5) | Horizon 2 (v1.6–v2.0) | Horizon 3 (v2.1+) |
|---|---|---|---|
| **Focus** | Solider le présent + fermer les trous V100 | Edge farm + supervision distribuée | Modèle maison + écosystème |
| **Infra** | 2 nœuds RJ45 (Puissance + Mini-PC) | + nœuds extensibles (V50) | Ferme locale auto-scalée |
| **IA** | Ollama partagé (déjà OK) | Offload sélectif par type de tâche | Distillé maison (V93) en edge |
| **RAG** | Qdrant + embeddings Ollama | Index multi-sources + hybride | RAG temps-réel sur capture |
| **Livrable** | V100 à 100% + 1er déploiement Mini-PC | Supervision 2→N nœuds | Agent autonome formé en local |

---

## 📦 Volume 1 — Clôture V100 (v1.3.0-opal) — *fondation*

> Reprend `docs/FEUILLE-DE-ROUTE-DEVELOPPEMENT.md` §B (12 volumes 🔲) + nettoyage `cursor/*`.

### V101 — Clôture des volumes 🔲 (sans impact fonctionnel mais à trancher)
- **Action** : pour chaque volume 🔲 (V21,V26,V35,V48,V50,V59,V60,V62,V67,V77,V89,V93) :
  soit **coder** (2-3/session, max 2 agents parallèles), soit marquer explicitement
  `hors-scope-v1.2.0` dans `HISTORIQUE-V100.md`.
- **Déjà partiellement présent** (à promouvoir ✅) : `core/offline_resilience.py` (V59),
  `core/model_distill.py` (V93).
- **Critère** : 0 volume 🔲 sans décision documentée.

### V102 — Nettoyage dépôt & release `v1.3.0-opal`
- Merger ou supprimer `cursor/merge-p1-portabilite-eabd`, `cursor/relecture-v100-suite-eabd`.
- Récupérer `modules/presence.py` (non commité, autre session) proprement → marquer V33 ✅.
- Tag `v1.3.0-opal` + `CHANGELOG` à jour (purge des références `v1.1.1` archives).
- **Critère** : `git status` propre, `py_compile` 100% modules, 1 branche `main`.

### V103 — Déploiement Mini-PC (tête 24/7)
- Cloner `Gaia-Opal-Work` sur Mini-PC (`10.0.0.2`), copier `config/gaia.minipc.json`→`gaia.json`
  + `.env.gaia-real.minipc.example`→`.env`.
- Valider : WinRM ou SSH, Ollama remote (`10.0.0.1:11434`), Qdrant local ou remote.
- **Script de bootstrap** : `installer/bootstrap_minipc.ps1` (idempotent, offline).
- **Critère** : Mini-PC démarre Gaia-Opal, délègue inférence au PC Puissance (testé E2E).

---

## 📦 Volume 2 — Edge Farm & supervision distribuée (v1.4–v1.6)

> Transforme le cluster 2 nœuds en ferme extensible N nœuds.

### V110 — Registry multi-nœuds (extension V50)
- `kernel/node.py` : passer de 2 nœuds codés en dur à un **registry dynamique**
  (découverte via ping RJ45 + announce mDNS local, jamais Wi-Fi).
- `NodeRegistry` : ajout/suppression à chaud, heartbeat, état `online/degraded/offline`.
- Config : `gc.cfg("cluster_nodes")` liste, fallback 2 nœuds par défaut.
- **Critère** : ajout d'un 3e nœud simulé → réparti les tâches sans redémarrage.

### V111 — Offload d'inférence sélectif (`gaia_offload.py`, V92)
- Router par **type de tâche** : vision/3D/gros LLM → Puissance ; présence/léger → Mini-PC.
- Contrat : `dispatch(task_type, payload) -> node` ; timeout + fallback local.
- Réutilise `ollama_host_port()` (déjà RJ45-aware).
- **Critère** : charge CPU Mini-PC < 30% sur tâche vision déléguée.

### V112 — Supervision IP (frigate_bridge, V92)
- `modules/frigate_bridge.py` : bridge NVR local (Frigate en conteneur Docker sur Puissance).
- RTSP local uniquement (Trust=0), détection objets via Ollama vision (`huihui4`).
- **Critère** : flux cam local → alertes sans appel externe.
- ✅ **Réalisé 2026-08-10 (cam réelle)** : UVC HD Camera USB → ffmpeg (dshow) →
  mediamtx (RTSP :8554/usb) → conteneur Frigate 0.17.2 (port 5000, config
  `installer/frigate-config.yml`, cam `usb` 640x480@5fps, détecteur CPU SSD COCO,
  track person/dog/cat/car) → `frigate_bridge.py` (frigate_url=127.0.0.1:5000).
  E2E vérifié : list_cameras → ['usb'], latest_snapshot → frame réelle 26 Ko,
  get_events → API live. Détection active (chat endormi sous le seuil).

### V113 — Résilience offline renforcée (V59)
- `core/offline_resilience.py` : dégradation gracieuse si un nœud tombe
  (SIM honnête, pas de crash). File de reprise au retour.
- **Critère** : coupure Puissance → Mini-PC continue (présence + chat local léger).

### V114 — Studio 3D complet (V94) ✅
- `apps/studio3d/` : panneau Gaia-Opal (génération thread + watchdog, liste modèles, aperçu PNG).
- `modules/gaia_3d.py` : daemon CadQuery chaud (build_from_spec, spec JSON sécurisé, 0 API LLM), rendu offline trimesh → PNG.
- **Critère** : scène → rendu offline ✅ vérifié en réel — `verify_v114_box.stl` (26 Ko, 520 triangles, watertight) + PNG 13 Ko en 23 s.

---

## 📦 Volume 3 — RAG & connaissance temps-réel (v1.5–v1.7)

### V120 — Qdrant comme backend RAG principal (activer v2.0)
- `modules/qdrant_index.py` : activer quand `qdrant_enabled=True`.
- Pipeline : MarkItDown → chunk (`rag_docs._chunk_text`) → embedding Ollama → upsert Qdrant.
- **Garde** : si Qdrant down → retombe sur `rag_docs` JSON local (zéro régression).
- **Critère** : `index_docs()` écrit dans Qdrant + `query()` hybride (sémantique+lexical).

### V121 — Indexation multi-sources
- Docs (`docs/`), `vault/`, captures (`captures/`), historique chat (mémoire court terme).
- `rag_judge` qualifie chaque chunk (sans LLM).
- **Critère** : requête sur capture récente → hit < 2s.

### V122 — RAG sur capture temps-réel
- Hook : toute capture cam/écran → MarkItDown si pertinent → indexé.
- **Critère** : « montre-moi ce qu'on a vu hier » → retourne la capture + contexte.

---

## 📦 Volume 4 — Modèle maison & distillation (v1.8–v2.0)

### V130 — Distillation locale (V93, `core/model_distill.py` existe)
- Table device→modèle edge (GGUF q4_K_M). Distiller un petit modèle de routage
  (intents Gaia) depuis nemotron-nano.
- **Critère** : modèle < 2GB qui route 90% des intents sans appeler le LLM 9B.

### V131 — Fine-tuning LoRA (V15, débloqué si VRAM suffisante)
- `unsloth` sur Puissance : LoRA domaine Gaia (logs, commandes, préférences user).
- **Critère** : perplexité ↓ vs base sur jeu de test maison.

### V132 — Évaluation continue
- `core/eval_loop.py` : bench périodique des modèles locaux (latence, qualité, taille).
- **Critère** : tableau de bord dans l'UI (panel « Modèles »).

---

## 📦 Volume 5 — Écosystème & ouverture (v2.1+)

### V140 — Écosystème open-source (V95)
- `github.py` : PR auto sur `Eliian3009/Gaia-Supervisor` + docs communautaires.
- Plugins tiers via `~/.hermes/plugins/` (séparation core/edges respectée).
- **Critère** : 1er plugin externe chargé sans toucher au core.

### V141 — CI local (V67) ✅ réalisé (0c3f98e)
- `automation/ci_local.py` : `py_compile` (core/modules/kernel) + pytest ciblé + git propre.
- Hook git `scripts/pre-push` (installé via `scripts/install-git-hooks.sh`) : venv CI prioritaire
  (`/d/Gaia/.venv`), PYTHONPATH de session nettoyé (pointait vers venv Hermes → crash
  torchvision `0xc0000139`), cible = tests des fichiers modifiés du push (merge-base).
- **Critère validé en réel** : test cassant (collecte) → push bloqué, exit 1 ;
  push sain → `TOUT OK ✅`, `721ab28..0c3f98e` poussé.
- Au passage : fix `sys.skip`→`pytest.skip` (test_rag_markitdown) + test_installer adapté
  au format ISPP (concaténation) ; suite complète 229 passed / 2 failed (échecs d'ordre
  pré-existants, passent isolés).

### V142 — Marketplace presets (V65, si réseau inter-instances)
- Partage de presets/personas entre instances locales (chiffré, opt-in).
- **Critère** : export/import persona entre 2 instances RJ45.

---

## 🗺️ Jalons de livraison

| Jalon | Contenu | Critère de sortie | Risque principal |
|---|---|---|---|
| **v1.3.0-opal** | Clôture V100 (🔲 tranchés) + Mini-PC déployé | Mini-PC délègue au Puissance (E2E) | WinRM/SSH Mini-PC |
| **v1.4.0-opal** | Edge farm V110-V114 | 3e nœud simulé réparti | Découverte réseau |
| **v1.5.0-opal** | RAG Qdrant V120-V122 | Index multi-sources + capture | Perf embedding |
| **v1.8.0-opal** | Distillation V130-V132 | Modèle routage < 2GB | Qualité distillation |
| **v2.0.0-opal** | Modèle maison + supervision N | Ferme auto-scalée | Complexité ops |
| **v2.1.0-opal** | Écosystème V140-V142 | Plugin externe chargé | Gouvernance |

---

## ⚠️ Risques & mitigations

| Risque | Mitigation |
|---|---|
| Qdrant non persistant (conteneur perdu) | Volume Docker `--volume gaia-qdrant-storage:/qdrant/storage` (déjà posé) |
| Dépendances WinError 5 (Defender verrouille `.pyd`) | Installer dans `site_ext` isolé + `--no-deps` (comme cv2) |
| Mini-PC injoignable (WinRM fermé) | Fallback SSH + bootstrap idempotent |
| Modèle 9B trop lourd pour routage temps-réel | Distillation V130 (modèle < 2GB) |
| Dispersion du dépôt (branches `cursor/*`) | Nettoyage V102 avant toute extension |
| Sur-ingénierie (KISS) | Chaque volume = 1 PR testée, pas de refactor cosmétique non requis |

---

## 🔗 Liens
- Roadmap V1-V100 : `docs/FEUILLE-DE-ROUTE-DEVELOPPEMENT.md`
- Plan exécution historique : `PLAN-DEV-OPAL.md`
- Config Mini-PC : `config/gaia.minipc.json` + `config/.env.gaia-real.minipc.example`
- Dépôt : https://github.com/Eliian3009/Gaia-Supervisor

> *Ce plan est vivant : à réviser à chaque jalon. Priorité P0 = stabilité/structure (V101-V103),
> P1 = distribution (V110-V114), P2 = RAG/connaissances (V120-V122), P3 = modèle maison (V130+).*
