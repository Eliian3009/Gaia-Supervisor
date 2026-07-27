# Gaia-Supervisor — Feuille de route

## État (2026-07-27)
- App bureau PyQt6 : 7 onglets (Supervision / Domotique / Mémoire / Réseau / Santé + Agenda / Courriel)
- Chat : nemotron-nano:9b (gros modèle = cohérence) par défaut, fallback qwen2.5:3b
- Config central : D:\Gaia\config\gaia.json (chat_model / voice_model / vision_model / ...)
- OAuth QR Google PKCE : token chiffré D:\Gaia\config\oauth_tokens.json
- OAuth Microsoft : codé (device-code), à enregistrer sur apps.dev.microsoft.com/?tenant=consumers
- Simulation/éval : gaia_sim.py (fiabilité 95.8% sur 3 modèles)
- Délégation code locale : gaia_coder.py (nemotron 9B, gratuit, validation py_compile)
- Build : standalone one-file 2.6 GB déployé D:\Gaia\bin\Gaia-Supervisor-standalone.exe
- Raccourci bureau : C:\Users\sangoku\Desktop\Gaia-Supervisor.lnk

## P1 — Fiabiliser ✅
- [x] gaia.json config central
- [x] chat nemotron configurable + fallback
- [x] rapport gaia_sim réel (nemotron/3b/14b)
- [ ] URI Google redirect : http://127.0.0.1:8001/oauth/callback (action user)

## P2 — Compléter app desktop ✅
- [x] Onglet Réseau (scan intrusif, identify, whitelist)
- [x] Onglet Mémoire RAG
- [x] Onglet Agenda (catégorie/priorité)
- [x] Onglet Courriel (QR Google + app password)
- [ ] Notifications desktop (intrusion / rappel agenda)
- [ ] Face recognition live dans Supervision

## P3 — Courriel complet
- [x] OAuth Google PKCE
- [x] OAuth Microsoft device-code (code prêt)
- [ ] Enregistrement Microsoft (apps.dev.microsoft.com/?tenant=consumers)
- [ ] Sync boîte + pièces jointes
- [ ] Règles auto (skills.py type JARVIS)

## P4 — Qualité / Skills ✅ partiel
- [x] gaia-desktop-build (pièges documentés)
- [x] gaia-coder-local (délégation nemotron)
- [ ] gaia-sim-reliability, gaia-chat-model-config, gaia-agenda-endpoints, gaia-desktop-shortcut
- [ ] Tests automatisés (tests/) intégrant gaia_sim
- [ ] PDF présentation + README livrable

## P5 — Vision long terme
- [ ] Multi-agent (5 agents : cyber/vision/domotique/agenda/voice)
- [ ] Apprentissage (learning_log + rag_judge)
- [ ] Mobile app dédiée (au-delà UI web)

## Série de tests (post-P5)
- Tests ad-hoc par protocole Q/R + parcours utilisateur
- Corriger/optimiser jusqu'à 100% fiable
- Optimiser réponses + ping (latence)
- Relecture finale : supprimer incohérences
