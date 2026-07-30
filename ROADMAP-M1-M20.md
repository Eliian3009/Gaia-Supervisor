---
tags: [gaia-supervisor, roadmap, milestones]
created: 2026-07-25
updated: 2026-07-28
---

# Roadmap Gaia-Supervisor — M1 à M20

> Compagnon IA local, 100% offline, privacy-first. Priorité robustesse > performance brute.
> Tout sur disque local (C:\ vault code, D:\Gaia fonctionnement/données).
> Liaison Mini-PC (tête) ↔ puissance exclusivement par RJ45 direct (10.0.0.x).

## M1 — Supervision caméra + vision ✅ LIVRÉ
- Flux MJPEG local (FFmpeg dshow → pipe → FastAPI)
- Vision @gemma4:12b (Ollama, RTX 4070 Ti)
- UI rétro sombre style Hermes, garde-fou anti-serveur-fantôme
- Tests : 8/8 verts (benchmark.py)

## M2 — Reconnaissance faciale ✅ LIVRÉ
- Haar (détection) + OpenCV DNN faceNet (embeddings 128-d)
- Clustering par individu, registry JSON sur D:\Gaia\faces\
- Eliian enregistré (référence + re-identification score 1.00)
- Venv isolé D:\Gaia\.venv (cv2 4.9 contrib, face_engine OK)

## M3 — Voix (STT/TTS local) ✅ LIVRÉ
- STT : faster-whisper (CTranslate2, GPU RTX 4070 Ti)
- TTS : Piper FR (offline, naturel)
- Pipeline : mic → STT → Ollama → TTS → enceintes
- Modèles téléchargés (Piper fr_FR-siwis + whisper small)

## M4 — Agent quotidien ✅ LIVRÉ
- Détection entrées/sorties (PresenceTracker : mouvement + visage, debounce)
- Agenda familial (JSON + LLM), accompagnateur de projets
- Adapté à la personne (mémoire des préférences via M6)

## M5 — Orchestration domotique 🔌
- Lier caméra/voix/IA aux objets (lumières, alertes)
- Home Assistant / n8n (optionnel, local)
- ⏳ Reporté : 1 seule caméra détectée (matériel)

## M6 — Mémoire & apprentissage 🧠 ✅ LIVRÉ (ce tour)
- `core/memory_store.py` UNIFIÉ : souvenirs (mots-clés) + RAG vecteur (vault, nomic-embed-text) + profils par individu
- 44 chunks du vault D:\Gaia\memory_vault indexés (embeddings Ollama)
- Personnalisation par individu (Eliian, etc.)

## M7 — Présence proactive & alertes ⚡ 🔧 EN COURS
- Agit sans demande : alerte inconnu, rappel départ, résumé journée
- `modules/alerts.py` (toutes branches) + `modules/presence.py` (ramené de memoir ce tour)
- À vérifier + brancher dans supervisor

## M8 — Multi-modalité & documents 📄
- RAG documents (PDF/MD) : `rag_docs.py` (mots-clés) + `image_rag.py` (images)
- Extraction vidéo (yt-dlp + Whisper), Docling/Stirling-PDF (optionnels)

## M9 — Sécurité défensive locale 🛡️
- `api_security.py` (safe_join path-traversal), `backup_integrity.py`, `archive_manager.py`
- Surveillance accès, détection intrusion réseau, verrouillage caméra, audit
- 100% défensif, jamais offensif

## M10 — Companion unifié (JARVIS-like) 🤖
- Une seule interface orchestre tout (voix + caméra + agenda + docs + sécu)
- Briques présentes : gaia_3d, gaia_agents, gaia_coder, gaia_sim, gaia_mesh, gaia_notify, gaia_offload, gaia_dreams*
- API unifiée + companion mobile/tablette (Tailscale, pas d'ouverture de port)

## M11 — Télémétrie & observabilité locale 📊
- Tableau de bord santé temps réel (CPU/GPU/RAM, flux caméra, latence LLM)
- Journal structuré + alertes seuil (health_dash.py existant à étendre)
- Aucune donnée externe : tout dans D:\Gaia\logs\

## M12 — Sauvegarde & continuité (future IA) 💾
- Backup automatique du vault (mémoire, visages, config) vers clef/NAS local
- `backup_integrity.py` + `archive_manager.py` à orchestrer
- Format portable pour « future IA » (export JSON+MD archivé)

## M13 — Mode multi-profils & commutation 🔄
- Profils par personne (Eliian, invité) : voix, préférences, droits
- Sélection auto par reco faciale (pont face_engine ↔ memory_store profiles)
- Isolation des données par profil

## M14 — Autonomie & boucle d'amélioration 🔁
- Le compagnon propose des améliorations (skills) après retour utilisateur
- Boucle : observation → suggestion → validation → apprentissage (M6)
- Jamais d'action sans accord (Trust=0)

## M15 — Déploiement & portabilité 🚀
- Build .exe (PyInstaller) + clé USB auto-config (déjà amorcé : Link-MiniPC.ps1, Steam-Link.ps1)
- Restauration 1-clic sur nouvelle machine (RJ45 + partage GaiaShare)
- Documentation utilisateur finale (offline)

## M16 — Réseau mesh multi-Mini-PC 🕸️
- Fédération de plusieurs têtes (gaia_mesh.py à étendre) : répartition de charge IA
- Le Mini-PC tête devient orchestrateur de plusieurs nœuds (puissance + têtes suppl.)
- Découverte de nœuds via cfg `mesh_nodes` (gaia_common), sync vault peer-to-peer local

## M17 — Vision avancée & compréhension scène 👁️
- Au-delà du visage : objets, posture, chute, anomalies (sécu personne âgée)
- Modèle de détection locale (YOLO/OWL-ViT offline) + alertes contextuelles M7
- Respect vie privée : zones floutées, pas d'enregistrement sans accord

## M18 — Companion narratif & créatif 🎨
- `gaia_dreams` (rêves/idées) + `gaia_dreams_image` (génération créative locale)
- Le compagnon propose des idées, histoires, visuels — 100% local (modèle image offline)
- Relié à M6 (profil) pour personnaliser le ton créatif

## M19 — Apprentissage continu & auto-évaluation 📈
- Le compagnon mesure sa propre qualité (métriques M11 + retours M6/M14)
- Ajuste seuils (face_config, présence) sans recompile
- Tableau d'auto-évaluation lisible par l'utilisateur (confiance, erreurs)

## M20 — Autonomie énergie & matériel 🔋
- Gestion basse conso : wake-on-LAN RJ45, mode veille intelligent
- Le Mini-PC tête s'allume sur présence détectée (caméra/base), s'éteint après inactivité
- 100% local, aucun cloud pour le réveil

## Ordre recommandé
M3 → M4 → M6 → M5 → M7 → M8 → M9 → M10 → M11 → M12 → M13 → M14 → M15 → M16 → M17 → M18 → M19 → M20

## Contraintes
- Aucune donnée externe (offline)
- Stockage lourd sur D:\Gaia (visages, archives, médias)
- Outils sécu = défensifs uniquement
- Liaison Mini-PC ↔ puissance : RJ45 direct uniquement (10.0.0.x), jamais Wi-Fi
- Norme : config via gaia_common (GAIA_BASE + chemins), bootstrap sys.path, aucun chemin en dur
