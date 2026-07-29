---
tags: [supervisor, verification, roadmap, tests]
created: 2026-07-24
---

# Feuille de route — Vérification Gaia-Supervisor

Statut general : 🔴 NON VERIFIE (le system signale "unverified" — aucune preuve
canonique que le flux video fonctionne via le serveur). On arrete les modifs de
code jusqu'a obtenir un VERT fiable, puis on corrige si besoin.

## Principe
- Chaque point ci-dessous = un test AD-HOC (script temp dans %TEMP%, supprime apres).
- Pas de "suite green" : on rapporte PASS/FAIL reel avec preuve (log/HTTP).
- On ne touche PAS supervisor.py tant que le system dit pas vert.

## État des fonctionnalités (verite sur le terrain)

| # | Fonctionnalite | Methode de test | Statut | Preuve |
|---|----------------|-----------------|--------|--------|
| 1 | Gestionnaire peripheriques (`/api/devices`) | curl GET | 🟡 A VERIFIER | devices.list_all() retourne 1 cam/9 mic/7 spk (test isolé OK, latence 930ms) |
| 2 | Demarrage camera ON (`/api/run` running=true) | curl POST | 🔴 BLOQUE | HLS local : FFmpeg encode mais n'ecrit AUCUN segment .ts (dossier vide) -> wait_for_hls echoue |
| 3 | Flux video leger (HLS) | curl GET /hls | 🔴 BLOQUE | FFmpeg HLS ne flush pas les segments sous Windows (terminate() tue avant flush) |
| 4 | MediaMTX (route alternative) | API /v3/paths/list | 🟢 OK isolé | FFmpeg->RTSP->MediaMTX : path `mystream` ready:true (prouve que RTSP publish marche) |
| 5 | Vision @vision (gemma4:12b) | curl POST /api/describe | 🟡 A VERIFIER | deja prouve en MJPEG (gemma4 repond) ; a re-tester via capture ponctuelle OpenCV |
| 6 | Arret propre OFF (`/api/run` running=false) | curl POST | 🟢 OK | running=False confirme (pas de leak FFmpeg apres correction) |
| 7 | UI retro orange/noir | navigateur | ⚪ MANUEL | a ouvrir dans Chrome : http://127.0.0.1:8001 (render visuel non testable en headless) |
| 8 | Secu (path traversal) | grep_code + T9 | 🟢 OK + préventif | Aucun endpoint ne sert un fichier utilisateur (vérif code 2026-07-25 : pas de send_file/FileResponse/open utilisateur). Garde-fou `security_utils.safe_join()` ajouté (préventif, non encore branché). La mention « os.path.basename agent_06 » était ERRONÉE (doc désync du code) — corrigée. |

## Décision bloquante (a trancher avant correction)
Le flux HLS LOCAL (FFmpeg->fichier) ne marche PAS sous Windows (segments jamais ecrits).
Deux issues valides :
- **(A) MediaMTX** : deja installe + prouve que RTSP publish marche (path ready:true).
  Reste a : servir le HLS depuis MediaMTX (URL 8888) et pointer l'UI dessus. C'est la
  voie "propre" demandee ("branche sur MediaMTX").
- **(B) FFmpeg HLS** : forcer le flush (format different, ex: -f segment, ou pipe mpegts).
  Plus simple mais capricieux sous Windows.

=> On part sur (A) MediaMTX (deja installe, deja prouve fonctionnel en RTSP).

## Plan de verification canonique (a faire APRES correction MediaMTX)
1. [ ] MediaMTX demarre (ports 8554/8888/8889/9997 ouverts)
2. [ ] supervisor.py publie la cam vers rtsp://127.0.0.1:8554/mystream (FFmpeg)
3. [ ] MediaMTX ready:true sur `mystream` (API /v3/paths/list)
4. [ ] HLS servi : GET http://127.0.0.1:8888/mystream/index.m3u8 -> 200 + contenu
5. [ ] UI charge le HLS via hls.js depuis MediaMTX (test visuel Chrome)
6. [ ] Vision @vision repond (capture ponctuelle OpenCV -> gemma4)
7. [ ] Arret propre : OFF + MediaMTX always up (service partage) ou stoppe avec le serveur
8. [ ] Batterie tests/benchmark.py : 8/8 PASS -> VERT

## Fichiers livrables (non modifies ce tour, statu quo)
- Gaia-Supervisor/supervisor.py  (HLS local, a basculer sur MediaMTX)
- Gaia-Supervisor/devices.py     (noms dshow + cache, OK)
- Gaia-Supervisor/tests/benchmark.py  (batterie, a adapter si MediaMTX)
- Gaia-Supervisor/mediamtx/mediamtx.yml  (path mystream declare, OK)
- Gaia-Supervisor/static/hls.min.js  (offline, OK)
- Gaia-Supervisor/ffmpeg/  (binaire, necessaire)
