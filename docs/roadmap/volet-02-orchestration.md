# VOLET II — ORCHESTRATION MULTI-AGENT (Volumes 11–20)

> Roadmap développement Gaia-Supervisor — palier 2/10
> Objectif : orchestration robuste, 3–8 agents, patterns 2026 (supervisor/handoff/group, A2A).

---

## Volume 11 — Pattern Supervisor
**STATUT : ✅ implémenté (vol. 11)** — `kernel/supervisor_agent.py` (SupervisorAgent, KernelService), `boot/supervisor.py` (IPC `supervisor.*`), exposé dans `kernel/__init__.py`. API : `supervise(goal, max_iterations, planner, worker, reviewer, synthesizer)` → boucle plan→act→observe bornée (`supervisor_max_iterations`, défaut 5) ; épuisement → état `partial` + reason ; journal progressif `supervisor.progress` au format « N/total — X% — statut ». Test ad-hoc : découpe ≥2 sous-tâches, délégation mock, budget dépassé, synthèse finale — GREEN.

**Objectif :** chef d'orchestre qui délègue aux agents spécialisés.

**Actions :**
- Implémenter un superviseur unique : reçoit la tâche, la découpe, délègue
- Rôles : planificateur, exécutants, relecteur (cf. `delegate_task` Hermes)
- Boucle plan → act → observe → itère (avec budget max d'itérations)
- Journal progressif « N/total — % — statut »

**Fichiers :** `core/orchestrator.py`, `kernel/`
**Test :** 10 tâches mixtes → 100 % routées via superviseur
**Critère :** 0 délégation orpheline, boucle bornée

---

## Volume 12 — Pattern Handoff
**STATUT : ✅ FAIT** — `kernel/handoff.py` — Handoff (objectif/état/décisions/fichiers), check_loop max 5. 20/20 checks.
**Objectif :** transfert de contexte sans perte entre agents.

**Actions :**
- Objet `Handoff` : résumé structuré (objectif, état, décisions, fichiers touchés)
- Serialisation JSON + reprise (l'agent suivant lit le résumé, pas l'historique brut)
- Détection de boucle de handoff (max 5)
- Validation : l'agent B refait la tâche seule et compare

**Fichiers :** `core/handoff.py`, `core/context.py`
**Test :** chaîne A→B→C, l'info critique traverse intacte
**Critère :** 100 % de fidélité du résumé, 0 hallucination de contexte

---

## Volume 13 — Pattern Group Chat
**STATUT : ✅ FAIT** — `kernel/group_chat.py` — vote, consensus pondéré, arbitre, plafond anti-bruit. 20/20 checks.
**Objectif :** collaboration concurrente et consensus.

**Actions :**
- Salon de discussion multi-agents (messages horodatés, rôles)
- Mécanismes : vote majoritaire, consensus pondéré, arbitre
- Utile pour : évaluation croisée, choix d'architecture
- Anti-bruit : plafond de messages par tour

**Fichiers :** `core/group_chat.py`
**Test :** 4 agents débattent d'un choix → décision < 10 tours
**Critère :** décision reproductible, trace complète

---

## Volume 14 — Protocol A2A (Agent-to-Agent)
**STATUT : ✅ FAIT** — `kernel/a2a.py` — AgentCard, registre, tâches, publish `a2a.task`. 20/20 checks.
**Objectif :** standard interopérable 2026.

**Actions :**
- Adopter la spec A2A : carte d'agent (capabilities), tâches, messages
- Adapter le bus interne au format A2A (JSON-LD léger)
- Découverte : annuaire des agents + leurs capacités
- Extension future : agents externes (autres machines/HF Spaces)

**Fichiers :** `core/a2a.py`, `core/registry.py`
**Test :** deux agents se découvrent et échangent une tâche
**Critère :** conformité au schéma A2A minimal

---

## Volume 15 — Mémoire d'agent
**STATUT : ✅ FAIT** — `kernel/agent_memory.py` — court terme (fenêtre glissante) + long terme persistant.
**Objectif :** mémoire court/long terme hiérarchisée.

**Actions :**
- Court terme : contexte de session (fenêtre glissante, compression)
- Long terme : `memory/` persistant (faits, préférences, leçons)
- Consolidation périodique (curation, dédup)
- Injection contextuelle au début de chaque session

**Fichiers :** `memory/`, `core/memory.py`
**Test :** session 2 rappelle un fait de session 1 sans aide
**Critère :** rappel > 80 % après 10 sessions

---

## Volume 16 — Limites & quotas
**STATUT : ✅ FAIT** — `kernel/budget.py` — quotas tokens/appels/file, alertes log. Exit 0.
**Objectif :** maîtrise du contexte et des coûts.

**Actions :**
- Plafond tokens par agent (hard + soft), compression automatique
- Quota d'appels par tâche et par heure
- File d'attente avec priorité, annulation propre
- Alertes sur dépassement (ntfy)

**Fichiers :** `core/budget.py`, `core/context.py`
**Test :** tâche gourmande → compressée sans perte de l'objectif
**Critère :** 0 OOM, 0 tâche tuée brutalement

---

## Volume 17 — Évaluation croisée (Juge/Avocat/Évaluateur)
**STATUT : ✅ FAIT** — `kernel/eval.py` — Juge/Avocat/Évaluateur, score pondéré, seuil. Exit 0.
**Objectif :** auto-évaluation multi-points de vue.

**Actions :**
- 3 rôles : Juge (critère strict), Avocat (défend), Évaluateur (score)
- Grille : exactitude, robustesse, conformité norme, perf
- Score composite + recommandation (valider/retravailler)
- Loop jusqu'à score ≥ seuil ou budget épuisé

**Fichiers :** `core/eval.py`
**Test :** 20 sorties évaluées → 100 % notées, 0 blocage
**Critère :** corrélation score/juge humain > 0,8

---

## Volume 18 — Auto-amélioration des prompts
**STATUT : ✅ FAIT** — `kernel/prompts.py` — contrats versionnés, journal échecs, A/B, validation humaine. Exit 0.
**Objectif :** prompts contractuels qui s'améliorent.

**Actions :**
- Prompts versionnés + contrat de sortie (schéma attendu)
- Analyse des échecs → proposition d'amélioration du prompt
- A/B : ancien vs nouveau prompt, métrique mesurée
- Validation humaine avant activation (Trust=0)

**Fichiers :** `core/prompts.py`, `prompts/`
**Test :** 3 prompts améliorés → +10 % de succès mesuré
**Critère :** amélioration prouvée, jamais d'auto-remplacement sauvage

---

## Volume 19 — Boucle ORA (Observation→Raisonnement→Action)
**STATUT : ✅ FAIT** — `kernel/ora_loop.py` — observe→reason→act→verify, trust 0-3, history rejouable. 23/23 checks.
**Objectif :** autonomie contrôlée (M14).

**Actions :**
- Cycle : observer (état) → raisonner (décision) → agir (outil) → vérifier
- Journal d'exécution complet pour rejeu
- Garde-fous : budget d'actions, outils autorisés, zones interdites
- Niveau d'autonomie configurable (Trust 0–3)

**Fichiers :** `core/loop.py`, `supervisor.py`
**Test :** tâche résolue en autonomie limitée (Trust=1)
**Critère :** 100 % des actions journalisées, rollback possible

---

## Volume 20 — Survie multi-agents
**STATUT : ✅ FAIT** — `kernel/fault_injection.py` — safe_run, run_isolated, incident_report. 10/10 checks.
**Objectif :** résister aux pannes d'interaction (principale cause d'échec prod).

**Actions :**
- Tests d'injection de fautes : agent muet, réponse corrompue, timeout
- Filet de sécurité : superviseur reprend la main si un agent déraille
- Isolation : un agent qui boucle ne bloque pas les autres
- Rapport post-incident auto (cause, impact, correctif)

**Fichiers :** `core/fault_injection.py`, `tests/`
**Test :** kill 1 agent en plein workflow → tâche reprise
**Critère :** taux de réussite fin > 85 % malgré les pannes

---

**Validation palier II :** 5 workflows multi-agents terminent sans intervention humaine.
