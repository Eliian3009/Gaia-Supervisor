# VOLET IX — DÉPLOIEMENT & DISTRIBUTION (Volumes 81–90)

> Roadmap développement Gaia-Supervisor — palier 9/10
> Objectif : livraison professionnelle (EXE, mise à jour, rollback, CI/CD) en contournant Device Guard proprement.

---

## Volume 81 — PyInstaller maîtrisé
**Objectif :** build one-file fiable et reproductible.

**Actions :**
- `build_exe.ps1` : one-file → `Desktop\Gaia-Opal-v0.1.exe` (143 Mo actuel)
- Spec : `build_opal.spec` versionné, exclusions (tests, docs)
- Inclure : venv, assets, thème, modèle (si léger)
- Build propre : machine de build isolée, venv neuf

**Fichiers :** `build_exe.ps1`, `build_opal.spec`, `deploy_exe.py`
**Test :** build complet → EXE lance l'UI
**Critère :** build reproductible < 10 min, EXE < 200 Mo

---

## Volume 82 — Signature & Device Guard
**Objectif :** contourner proprement le blocage des EXE non signés.

**Actions :**
- Constat : Device Guard bloque les EXE non signés (fait)
- Fallback éprouvé : `.bat`/`.lnk` (raccourci bureau)
- Option : certif auto-signé (test) → évaluer l'ajout au store local
- Documenter le choix : EXE signé = livrable pro, .bat = fallback

**Fichiers :** `Lancer-GaiaOpal-Log.bat`, `Install-DesktopShortcut.ps1`
**Test :** double-clic .lnk → UI lancée, log créé
**Critère :** 1 launcher à jour, pas de doublon

---

## Volume 83 — Raccourcis & lancement
**Objectif :** expérience utilisateur sans friction.

**Actions :**
- Raccourci bureau « Gaia-Opal (Log).lnk » → .bat → `gaia_opal_run.py` (re-exec venv)
- Log visible : `D:\Gaia\logs\gaia_opal.log` ouvert à la demande
- Icône propre, description, icône du .lnk
- Un seul launcher de référence (pas de doublon)

**Fichiers :** `Install-DesktopShortcut.ps1`, `Lancer-GaiaOpal-Log.bat`
**Test :** install shortcut → lancement par double-clic
**Critère :** 0 doublon, lancement < 10 s

---

## Volume 84 — Mises à jour automatiques
**Objectif :** livrer les correctifs sans friction.

**Actions :**
- Manifeste de version (VERSION + JSON : hash, notes)
- Vérification au démarrage (opt-in, LAN/HTTP)
- Téléchargement → vérif hash → swap atomique → relance
- Rollback automatique si le nouveau build échoue au boot

**Fichiers :** `core/updater.py`, `VERSION`
**Test :** simuler une MAJ → nouvelle version active
**Critère :** MAJ < 5 min, 0 état corrompu

---

## Volume 85 — Distribution RJ45 (2 nœuds)
**Objectif :** déployer sur Mini-PC et Puissance.

**Actions :**
- Bundle : EXE + config + models → partage RJ45 (SMB local signé)
- Synchronisation versionnée entre nœuds
- Script `Link-MiniPC.ps1` : déploiement push/pull
- Vérification post-déploiement (hash, version)

**Fichiers :** `Link-MiniPC.ps1`, `Setup-MiniPC-Access-Robust.ps1`
**Test :** déployer la v1.1 sur les 2 nœuds → version homogène
**Critère :** déploiement < 10 min, 0 divergence

---

## Volume 86 — Conteneurisation (évaluer)
**Objectif :** isolation optionnelle des services.

**Actions :**
- Docker Desktop présent (vu sur la machine) → évaluer les bénéfices
- Candidates : RAG, API, workers — pas la UI PyQt6
- Compose local + volumes + healthchecks
- Si non pertinent : documenter pourquoi (décision)

**Fichiers :** `deploy/docker/`, `docker-compose.yml`
**Test :** service conteneurisé → healthcheck OK
**Critère :** décision documentée + POC validé ou refusé

---

## Volume 87 — CI/CD
**Objectif :** build et tests automatisés.

**Actions :**
- Pipeline : lint → tests unitaires → tests intégration → build EXE → artifacts
- Exécution locale (pas de cloud nécessaire) : script séquentiel
- Gates : tests verts avant build, hash + version auto
- Journal de build horodaté

**Fichiers :** `scripts/ci/`, `Lancer-Checklist-V1.0.1.bat`
**Test :** pipeline complet → artifact + rapport
**Critère :** pipeline < 20 min, 0 gate sauté

---

## Volume 88 — Releases versionnées
**Objectif :** livrables propres et traçables.

**Actions :**
- Tag git `vX.Y` à chaque release (fait sur les versions précédentes)
- `VERSION` à jour + CHANGELOG (auto)
- Notes de release : changements, tests, breaking changes
- Archive : EXE + checksums + docs

**Fichiers :** `VERSION`, `CHANGELOG.md`
**Test :** release complète → tag + archive + notes
**Critère :** 0 release sans tag ni notes

---

## Volume 89 — Rollback & récupération
**Objectif :** revenir en arrière sans panique.

**Actions :**
- 3 dernières versions conservées (EXE + config)
- Sauvegarde config avant chaque MAJ
- Procédure de rollback documentée (copier-coller)
- Test réel : revenir v0.9 depuis v1.0 → fonctionnel

**Fichiers :** `core/updater.py`, `docs/ROLLBACK.md`
**Test :** rollback simulé → état antérieur intact
**Critère :** rollback < 5 min, 0 perte de données

---

## Volume 90 — Télémétrie opt-in
**Objectif :** amélioration basée sur les données, sans fuite.

**Actions :**
- Événements anonymes : version, erreurs, usage des modules (jamais de contenu)
- Opt-in explicite au premier lancement
- Export local consultable, suppression facile
- Conforme : pas d'IP, pas de chemins, pas de prompts

**Fichiers :** `core/telemetry.py`, `config/gaia.json`
**Test :** activer/désactiver → effet immédiat
**Critère :** 0 donnée sensible collectée, opt-out en 1 clic

---

**Validation palier IX :** EXE signé ou fallback .bat documenté, MAJ + rollback testés, release v1.1.
