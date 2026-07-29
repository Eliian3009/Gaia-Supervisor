# 🗺️ ROADMAP — Gaia-Supervisor

**📌 Source de vérité unique : [`ETAT-PROJET.md`](ETAT-PROJET.md)** — état réel vérifié
(compilation + smoke-test live + build .exe du 28/07).

Les anciens fichiers de suivi (`ROADMAP-REMAINING.md`, `VERIFICATION-ROADMAP.md`,
`M3-M4-M6-ROADMAP.md`, `PHASE1-ROADMAP.md`, `ROADMAP-M1-M10.md`) étaient désynchronisés
(contradictions sur M6 / HLS). Ils sont archivés dans `docs-archive/` pour référence
historique et ne doivent plus être mis à jour — toute modification passe par `ETAT-PROJET.md`.

## Résumé éclair (28/07)
- ✅ Livré+vérifié : M1, M2, Phase 1, M3, M4, **M6 (.exe buildé + déployé)**.
- ⏳ Reste : OAuth Microsoft (app côté Microsoft), présence→notif, mode veille,
  découpage `supervisor.py` (84 endpoints), chemins config, reconnexion FFmpeg, polish UX.
- 🟡 Reporté (matériel) : M5 multi-caméra (1 seule caméra).

Voir `ETAT-PROJET.md` pour l'état détaillé, l'architecture et l'env/build.
