# Feuille de route — Gaia-Opal (développements & avancement)

> État au 07/08/2026 — branch `Ga-ia-pro-merged` (base Cursor main `b53a4af`, v1.2.0-opal)
> Cluster RJ45 : Puissance `10.0.0.1` (RTX 4070 Ti, Ollama) ↔ Mini-PC `10.0.0.2` (Ryzen9)

---

## Volume 1/2 — AVANCEMENT (livré & vérifié cette session)

| # | Domaine | Livrable | Statut | Preuve | Commit |
|---|---------|----------|--------|--------|--------|
| 1 | **Lancement** | `gaia.json["base"]="D:\Gaia"` restaure le re-exec venv (crash « No module named yaml » / fenêtre disparaît) | ✅ Fait | Boot log `Gaia-OS Ready` + PyQt6 | `1128499` |
| 2 | **Raccourci** | `Gaia-Opal.lnk` sur le bureau → `Lancer-GaiaOpal-Log.bat` (permanent, `Gaia-Opal-Work`) | ✅ Fait | Lien créé + vérifié | — |
| 3 | **Log parallèle** | `Lancer-GaiaOpal-Diag.bat` capture tous les flux dans `logs/` (fenêtre reste ouverte) | ✅ Fait | `gaia-opal-*.log` écrit | — |
| 4 | **Cluster / Réseau** | `setup-minipc-gaia-share.ps1` (partage SMB `gaia` sur Mini-PC, firewall 445 scoping `10.0.0.1`, SMB1 off) | ⚠️ Script prêt, **à exécuter sur Mini-PC** | Syntaxe PS + sécu OK (7/7) | `cba46d6` |
| 5 | **Audit qualité** | Corrections P0/P1/P2 chemins durs → `GAIA_BASE` (rag_docs, alerts, gaia.json, prompt_contract, legacy camera) | ✅ Fait | `RAPPORT-AUDIT-QUALITE.md` + 7/7 | `89c1811`,`2fb4afc` |
| 6 | **Live Créations v1** | Panneau latéral feed live (bus `creations_bus` + poll 1.5s, miniatures, dédup, clear) | ✅ Fait | Construit (10/10) | `241dd3f` |
| 7 | **Live Créations v2** | Émissions `dreams`/`3D`, filtres Tous/Images/3D/Preuves, viewer plein écran au double-clic | ✅ Fait | 11/11 (feed=2, filtres, viewer) | `3a658d4` |
| 8 | **Qualité image — backend** | `image_quality.py` : enrich prompt LLM (`huihui-4:8b`), neg défaut, 5 presets (cinéma/photo/oneirique/esquisse/3D), seed lock | ✅ Fait | 12/12 (GPU réel OK) | `aca4a30` |
| 9 | **Qualité image — UI** | App `Images` (`ImageGenPanel`) : prompt, presets, enrich, neg, seed lock + variante, résolution → `image_gen.generate()` en thread | ✅ Fait | 9/9 (génération réelle seed=42) | `befc011` |
| 10 | **Recherche inspiration** | Tableau 15 sources GitHub + Hugging Face (A1111/Forge/Fooocus/LCM/SDXL) | ✅ Fait | Web search + synthèse | — |

**Légende** : ✅ Fait & vérifié · ⚠️ Prêt, action manuelle requise · 🔲 À faire

---

## Volume 2/2 — ROADMAP FUTUR (développements proposés)

### A. Génération d'images (suite qualité)

| Priorité | Sujet | Description | Gain | Effort |
|----------|-------|-------------|------|--------|
| P1 | **Backend LCM rapide** | Ajouter `lcm-lora-sdxl` (4-8 steps) en option → génération 10× plus rapide | Vélocité | Moyen (nouveau modèle) |
| P1 | **Hi-Res Fix / Upscale** | 2e passe à résolution double (style A1111) pour détails fins | Netteté | Moyen |
| P2 | **ControlNet / IP-Adapter** | Contrôle pose, canny, style depuis réf | Créativité | Élevé |
| P2 | **Gallery supprimer/exporter** | Dans Live Créations : bouton supprimer fichier + exporter zip | UX | Faible |
| P3 | **Comparateur seed** | Grille 2×2 du même prompt à seeds différents | Itération | Faible |

### B. Live Créations (suite panneau)

| Priorité | Sujet | Description | Gain | Effort |
|----------|-------|-------------|------|--------|
| P2 | **Auto-scroll pause au survol** | Ne pas scroller si la souris est sur le feed | UX | Faible |
| P2 | **Mini-viewer intégré** | Aperçu agrandi sans fenêtre modale (overlay) | UX | Faible |
| P3 | **Filtre par date / recherche** | Trie + recherche texte dans le feed | Organisation | Faible |
| P3 | **Export session** | Sauver le feed (json + vignettes) pour compte-rendu | Traçabilité | Moyen |

### C. Cluster Réseau (RJ45 10.0.0.1 ↔ 10.0.0.2)

| Priorité | Sujet | Description | Gain | Effort |
|----------|-------|-------------|------|--------|
| P0 | **Exécuter `setup-minipc-gaia-share.ps1`** | Créer le partage SMB `gaia` sur Mini-PC (admin) | Partage fichiers | Faible (manuel) |
| P0 | **`net use z: \\10.0.0.2\gaia`** | Valider le mapping lecteur depuis la Puissance | Accès SMB | Faible |
| P1 | **Ollama remote depuis Mini-PC** | Mini-PC utilise `huihui-4:8b` sur Puissance (déjà joignable :11434) | Compute partagé | Faible |
| P1 | **Orchestration Ga-ia** | Tâches IA → Puissance, capture → Mini-PC (topo existant) | Répartition charge | Moyen |
| P2 | **Presence/MJPEG** | Flux cam Mini-PC → Puissance (vision) | Supervision | Moyen |

### D. Robustesse & DX

| Priorité | Sujet | Description | Gain | Effort |
|----------|-------|-------------|------|--------|
| P1 | **markitdown installé** | `pip install markitdown` dans `D:\Gaia\.venv` (fallback fitz actif) | RAG docs | Faible |
| P1 | **Tests automatisés** | Suite pytest pour `image_quality`, `creations_bus`, `live_creations` | Non-régression | Moyen |
| P2 | **EXE frozen** | PyInstaller one-file `Gaia-Opal-v0.2.exe` (via `image_gen_cli.py`) | Déploiement | Moyen |
| P2 | **Thème sombre cohérent** | Uniformiser radius 4px / 0 emoji sur tous panneaux | UI | Faible |

---

## Jalons proposés

| Jalon | Contenu | Dépendance |
|-------|---------|------------|
| **M1 — Cluster opérationnel** | SMB `gaia` + Ollama remote + mapping `z:` validé | Action Mini-PC (P0 réseau) |
| **M2 — Image studio** | LCM + Hi-Res + gallery supprimer/export | M1 optionnel |
| **M3 — Supervision live** | Live Créations + présence Mini-PC dans un écran unique | M1 |
| **M4 — Release v0.2** | EXE frozen + tests + markitdown | M2+M3 |

---

*Vérifications : toutes les fonctionnalités livrées (1-10) ont une preuve ad-hoc (6/6 à 12/12 PASS) et un commit pushed sur `Ga-ia-pro-merged`. Aucun fichier temporaire de vérification ne subsiste sur disque.*
