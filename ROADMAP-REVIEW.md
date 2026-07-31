# FEUILLE DE ROUTE — Gaia-Supervisor (avec temps estimés)

Mise à jour : 2026-07-31. Basée sur l'état réel (branches fusionnées dans `main`,
EXE rebuildé, function-calling branché, correcteur Nemotron Ultra opérationnel).

## Légende
- ⏱️ = temps estimé (sans le temps de réflexion/validation humaine)
- 🔴/🟡/🟢 = priorité / risque
- BL = background (lancer et oublier, notifié à la fin)

---

## PHASE A — Correcteur Nemotron Ultra (EN COURS)

| # | Tâche | ⏱️ | État |
|---|---|---|---|
| A1 | Pull `nemotron-3-ultra:cloud` (Ollama) | 1 min | ✅ fait |
| A2 | `code_reviewer.py` : correcteur + mode réflexion + retry | 15 min | ✅ fait |
| A3 | `code_review_supervisor.py` : scan projet + rapport | 20 min | ✅ fait |
| A4 | Route `/api/code_review` + outil ToolRegistry `review_code` | 10 min | ✅ fait |
| A5 | **Scan complet 106 fichiers → `REVIEW-REPORT.md`** | **~80 min (BL)** | 🟡 en cours (proc_b55b09b2936b) |
| A6 | Supervision humaine des corrections (par batch de 10) | ~30 min | ⏳ apès A5 |

**Sous-total A** : ~2h30 (dont ~80 min BL déjà lancé).

---

## PHASE B — Application des corrections (supervisées)

| # | Tâche | ⏱️ | État |
|---|---|---|---|
| B1 | Trier `REVIEW-REPORT.md` : P0 (bugs/security) vs P1 (norme) vs P2 (style) | 15 min | ⏳ |
| B2 | Apply P0 (bugs critiques + fuites chemin/IP en dur) | 30 min | ⏳ |
| B3 | Apply P1 (conformité norme gaia_common.cfg) | 45 min | ⏳ |
| B4 | Tests ad-hoc post-apply (import + smoke) | 20 min | ⏳ |
| B5 | Commit `fix(review): corrections Nemotron Ultra supervisées` | 5 min | ⏳ |

**Sous-total B** : ~2h (supervisé, pas automatique).

---

## PHASE C — Nemotron v3 (portail Hermes)

| # | Tâche | ⏱️ | État |
|---|---|---|---|
| C1 | Récupérer endpoint portail Hermes (nemotron v3) | 5 min | ⏳ (à confirmer) |
| C2 | Brancher `reviewer_base` + `reviewer_model` dans `code_reviewer.py` | 10 min | ⏳ |
| C3 | Comparatif coding : Ultra cloud vs v3 sur 3 fichiers réels | 30 min | ⏳ |
| C4 | Choisir le meilleur correcteur (qualité + latence + offline?) | 10 min | ⏳ |

**Sous-total C** : ~1h (dépend accès portail).

---

## PHASE D — Robustesse & EXE

| # | Tâche | ⏱️ | État |
|---|---|---|---|
| D1 | Test EXE Bureau double-clic (user) | 5 min | ⏳ (user) |
| D2 | Vérifier reconnexion auto caméra après reboot EXE | 15 min | ⏳ |
| D3 | Rebuild EXE post-corrections (si B applique) | 10 min | ⏳ |
| D4 | Raccourci Bureau + startup Windows (option) | 10 min | ⏳ |

**Sous-total D** : ~40 min.

---

## PHASE E — Déploiement Mini-PC = VPS Hermes (sans VM, lien RJ45 direct)

> **Décision 2026-07-31** : pas de VM. Gaia tourne sur 2 nœuds physiques :
> - **PC Puissance** (cette machine, 10.0.0.1, RTX 4070 Ti) = runtime + Ollama compute
> - **Mini-PC = VPS Hermes** (Ryzen9 8845HS, 10.0.0.2) = tête : capture, présence, capteurs
> Le kernel (`os.py` + `kernel/`) gère déjà cette topologie (`kernel/node.py` :
> `pc-puissance` + `mini-pc` ; `kernel/gaia.py` : dispatch IA→Puissance / capture→Mini-PC).
> `vm-gaia` supprimé de `NodeRegistry` (preuve ad-hoc OK).

| # | Tâche | ⏱️ | État |
|---|---|---|---|
| E1 | Préparer le bundle Gaia pour Mini-PC/VPS Hermes (venv Python 3.13 + deps + kernel) | 30 min | ⏳ |
| E2 | Script auto-lien Mini-PC (IP 10.0.0.2, firewall, map G:) | 20 min | ⏳ |
| E3 | `os.py` boot sur Mini-PC en mode HEAD (capture/présence) | 30 min | ⏳ |
| E4 | Lien RJ45 direct Puissance ↔ Mini-PC : ping + Ollama reachable | 15 min | ⏳ |
| E5 | Dispatch réel : tâche IA→Puissance, tâche capture→Mini-PC (test) | 30 min | ⏳ |
| E6 | **H24/7j** : service auto-start Mini-PC (systemd user / PowerShell planifié) | 20 min | ⏳ |
| E7 | **Cron 5h** : recherche MAJ modèles Ollama + apps Gaia (script `update_check.py`) | 25 min | ⏳ |
| E8 | **Cron 6h** : redémarrage auto sauf si MAJ en cours (flag lock `updating.lock`) | 20 min | ⏳ |

**Sous-total E** : ~2h45 (déploiement physique, nécessite accès Mini-PC + câble RJ45).

---

## PHASE G — UI Offline/Online (modèles Gaia-Opal)

> Demande user 2026-07-31 : bouton Offline/Online + voyant d'état + dropdown modèles
> agencé selon l'état (offline = nemotron-nano:9b local ; online = nemotron-3-ultra:cloud + nemotron v3 portail).

| # | Tâche | ⏱️ | État |
|---|---|---|---|
| G1 | `supervisor.py` : route `/api/models` (liste filtrée par état offline/online + ping cloud) | 30 min | ⏳ |
| G2 | `gaia_app.py` : bouton Offline/Online + voyant (vert/rouge) + dropdown dynamique | 45 min | ⏳ |
| G3 | Variable `ONLINE` globale + bascule runtime (sans redémarrage) | 20 min | ⏳ |

**Sous-total G** : ~1h35.

## PHASE F — Documentation & registre

| # | Tâche | ⏱️ | État |
|---|---|---|---|
| F1 | `REGISTRE.md` déjà fait (138 outils, pipelines) | — | ✅ |
| F2 | `CHANGELOG.md` déjà fait (v1.3) | — | ✅ |
| F3 | README déjà à jour (v1.3, 151 outils) | — | ✅ |
| F4 | Doc correcteur (`docs/code-reviewer.md`) | 15 min | ⏳ |
| F5 | Roadmap M8-M11 (RAG, sécu défensive) | 30 min | ⏳ planifié |

**Sous-total F** : ~45 min.

---

## TOTAL ESTIMÉ (restant)
- **BL déjà lancé** : ~80 min (scan A5, tourne)
- **A6 + B (supervisé)** : ~4h30
- **C (v3 portail)** : ~1h
- **D (EXE user)** : ~40 min
- **E (Mini-PC physique, sans VM)** : ~2h
- **F (doc)** : ~45 min

**≈ 9h de travail** (hors attente BL + validation humaine B).
Le goulot : A5 (scan, 80 min BL) puis B (supervision manuelle, ~2h30).

> **Note topologie** : pas de VM. 2 nœuds physiques RJ45 direct :
> PC Puissance (10.0.0.1, RTX 4070 Ti) + Mini-PC (10.0.0.2, Ryzen9).

## Prochaines étapes immédiates
1. ⏳ Attendre A5 (notification à la fin du scan).
2. ⏳ Lire `REVIEW-REPORT.md` → trier P0/P1/P2.
3. ⏳ Appliquer P0/P1 supervisés (B2/B3).
4. ⏳ Tester + commit (B4/B5).
