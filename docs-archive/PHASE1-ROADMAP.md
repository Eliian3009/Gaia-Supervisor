# Phase 1 — Reconnaissance faciale intégrée (feuille de route)

> Intégration de `face_engine` (OpenCV DNN faceNet, option A2) dans `supervisor.py`.
> Détection mouvement → capture → identification → sauvegarde sur D:\Gaia\faces.

## État (vérifié ad-hoc)

| Étape | Statut | Preuve |
|-------|--------|--------|
| face_engine.py (Haar + faceNet) | ✅ créé, détection vérifiée | `hermes-verify-haar2.py` : 2 visages stables, Eliian score=1.00 |
| Import face_engine dans supervisor.py | ✅ OK | `face_engine_ok=True` |
| Routes /api/faces + /api/recognize | ✅ créées | serveur répond 200 |
| Thread recognition_loop (mouvement) | ✅ créé | motion=False (pas de mouvement au test) |
| /api/recognize trouve un visage | ❌ ÉCHEC | "aucun visage" — détecteur Haar rate dans supervisor |
| Eliian enregistré | ✅ fait | D:\Gaia\faces\known\Eliian\ |
| Commit + push GitHub | ✅ fait | 9d3de44369 |

## Bloqueur actuel
`/api/recognize` renvoie "aucun visage" alors que `face_engine` seul trouve des visages.
Investigation à faire : le provider `_frame_for_reco()` (STATE["latest_jpg"]) peut être
moins exposé que la capture directe. À vérifier en capturant la frame utilisée.

## Prochaines étapes
1. Diagnostiquer pourquoi /api/recognize rate (capturer frame _frame_for_reco)
2. Ajuster le seuil de mouvement / params Haar si besoin
3. Relancer la vérif ad-hoc
