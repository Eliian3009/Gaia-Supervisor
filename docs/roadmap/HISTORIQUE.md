# 📜 HISTORIQUE DE PROGRESSION — GAIA 100 VOLUMES

> Journal continu : où on en est, ce qui a été fait, pourquoi.
> Mis à jour à chaque palier/volume. Source de vérité pour la reprise.

---

## ÉTAT GLOBAL

**Objectif :** 100 volumes / 10 paliers
**Position actuelle :** Palier V (vols 41-50) — V41-42 faits, V43-44 en cours
**Progression : 42/100 volumes** (42 %)

## ⚠️ ACTION MANUELLE UTILISATEUR REQUISE (trouvée par l'audit V41)
- **UAC `ConsentPromptBehaviorAdmin=2`** au lieu de 5 (prompt non requis pour admin — faille).
  Commande à exécuter en **PowerShell admin** (clic droit → « Exécuter en tant qu'administrateur ») :
  `reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System" /v ConsentPromptBehaviorAdmin /t REG_DWORD /d 5 /f`
- **NetBIOS encore ACTIF** (3 interfaces `TcpipNetbiosOptions=0`, 15 noms nbtstat — V44 honnête).
  Exécuter en **PowerShell admin** : `powershell -ExecutionPolicy Bypass -File scripts\security\disable_llmnr.ps1`
- L'élévation UAC depuis les outils échoue (piège connu) → l'utilisateur lance manuellement.

## ✅ PALIER V EN COURS (vols 41-50) — SÉCURITÉ
- V41 audit continu : audit_security.py (10 checks, rejouable 0.9 s) + tests/security ✅
- V42 restriction réseau : network_restrict.py (scan 0.0.0.0, fallback netstat, JSON) — 387 warnings réels (services Windows exposés) ✅
- V43 SMB/RDP/IIS + V44 LLMNR/NetBIOS : 🔄 agents en cours

## ✅ PALIER IV EN COURS (vols 31-40) — UI/UX
- V31 architecture UI : IP cluster via gc.cfg (plus de 10.0.0.1/2 en dur), bannière MODE DÉGRADÉ, shutdown kernel propre (release_boot_lock + k.shutdown) ✅
- V32 thème unifié : ui/theme.py (THEME tokens, sync, build_qss, apply_theme), card_styles 0 hex en dur, CONVENTIONS documentées ✅
- V33 panneaux dynamiques + V34 modes Expert/Simple : 🔄 agents en cours

## ✅ PALIER III COMPLET (vols 21-30) — LLM & INFÉRENCE
- V21 orca_orchestrator (normalisation host + retry + logs) ✅
- V22 pool modèles (16 modèles, profils défaut/code/vision/rapide) ✅
- V23 RAG Gaia (zéro chemin dur, citations sourcées) ✅
- V24 bench GGUF (Q4/Q5/Q6 + règle 8B/9B) ✅
- V25 fallback OpenRouter (nemotron-3-nano si Ollama KO) ✅
- V26 streaming + timeouts progressifs ✅
- V27 cache sémantique (empreinte/TTL/similarité/persistance) ✅
- V28 éval modèles (30 questions, score/latence) ✅
- V29 fine-tune LoRA (dataset 51 ex, Modelfile ajouté) ✅
- V30 observabilité (observe_llm + telemetry) ✅
- Commit : `vol27-30` (PALIER III COMPLET)
- Note : agents finissent en erreur 429/524 mais écrivent le code → vérification ad-hoc systématique (hermes-verify-*.py %TEMP%) avant chaque commit.

## 🔬 REVUE GLOBALE (2 agents) — FAITE & CORRIGÉE
- **P0-1 deadlock** `budget.stats()` → corrigé (calcul inline sous lock) ✅
- **P1-1** modules 15-18 orphelins → exportés dans `kernel/__init__.py` ✅
- **P1-3** `_history` non borné → fenêtre glissante 100 ✅
- **P1-4** imports morts `gaia_common.cfg.get_config` (kernel.py + boot.py) → `core.gaia_common.cfg` ✅
- **P1-6** vocabulaire : `power_ip`→`compute_ip`, docstring trace `vm`→`compute` ✅
- **P2-2** imports morts make_message retirés (4 modules) ✅
- **P2-4** log.warning sur refus budget ✅ · **P2-13** selftest couvre palier II ✅
- Commit : `vol14 + revue` (11 fichiers, +361)

| Palier | Volumes | Thème | Statut |
|--------|---------|-------|--------|
| I | 1-10 | Fondations & Kernel | ✅ TERMINÉ |
| II | 11-20 | Orchestration Multi-Agent | 🔄 8/10 (11-18 ✅, 19-20 en cours) |
| III | 21-30 | LLM & Inférence | ⏳ |
| IV | 31-40 | UI/UX Gaia-Opal | ⏳ |
| V | 41-50 | Sécurité & Hardening | ⏳ |
| VI | 51-60 | Unreal Engine & 3D | ⏳ |
| VII | 61-70 | Vision & Capture | ⏳ |
| VIII | 71-80 | Outils & Intégrations | ⏳ |
| IX | 81-90 | Déploiement & Distribution | ⏳ |
| X | 91-100 | Qualité & Observabilité | ⏳ |

---

## LOG PAR VOLUME

### Palier I — Fondations & Kernel (TERMINÉ)
| Vol | Contenu | Commit | Vérif |
|-----|---------|--------|-------|
| 1 | Boot robuste : garde-fou 3×→dégradé, boot.lock orphelin, boot.log, release lock | 6449b40 | 14/14 |
| 2 | gaia_common : gc.path, gc.run_cmd (utf-8), 24 chemins en dur corrigés | 40ad1d7 | 5/5 |
| 3 | Bus IPC : format {id,type,payload,ts}, transport HTTP, heartbeat 5s, outbox/replay | 9fd5aae | 11/11 |
| 4 | NodeRegistry : 2 nœuds exacts (compute/head), ping, status, persistance | 75ea4ad | 18/18 |
| 5 | Dispatcher : priorités P0/P1, routage type→nœud, retry backoff 3×, status | 0968297 | 9/9 |
| 6 | Supervision services : restart auto max3→dégradé, register_child, orphan_threads, shutdown<5s | ff930bd | exit 0 |
| 7 | Persistance : core/state_store.py (atomique, versionné, checkpoints) | v7 | 18/18 |
| 8 | Logging : core/logger.py (JSON {ts,niveau,module,message}, rotation 10Mo×5) | v8 | exit 0 |
| 9 | Config : config/gaia.json.example (62 clés), gc.validate_config au boot | v9 | 7/7 |
| 10 | Packaging : kernel/selftest.py (8 checks), test_boot_chain.py, smoke_test --boot GREEN | 8103ce4 | exit 0 |

**Palier I = noyau solide :** selftest complet config→bus→registry→dispatch→shutdown<5s.

### Palier II — Orchestration Multi-Agent (EN COURS)
| Vol | Contenu | Commit | Vérif |
|-----|---------|--------|-------|
| 11 | Pattern Supervisor : découpe, délégation, budget itérations, journal N/total/% | 🔄 agent en cours | — |
| 12 | Pattern Handoff : transfert contexte, détection boucle max 5 | 🔄 agent en cours | — |
| 13 | Pattern Group Chat : salon, vote majoritaire, consensus pondéré, arbitre | 🔄 agent en cours | — |
| 14 | Protocol A2A : carte d'agent, découverte, format standard | ⏳ | — |
| 15 | **Mémoire d'agent : court/long terme, persistance, context_block** | ✅ commité | exit 0 |
| 16 | **Limites & quotas : budget tokens/appels, file P0 bornée** | ✅ commité | exit 0 |
| 17 | **Évaluation croisée : Juge/Avocat/Évaluateur, boucle jusqu'au seuil** | ✅ commité | exit 0 |
| 18 | **Prompts auto-amélioration : contrat versionné, A/B, validation humaine** | ✅ commité | exit 0 |
| 19 | Boucle ORA (Observation→Raisonnement→Action) | ⏳ | — |
| 20 | Survie multi-agents : injection de fautes, filet de sécurité | ⏳ | — |

---

## MÉTHODE (pourquoi ça se passe comme ça)

1. **1-3 agents en parallèle** (max 3 concurrents, sinon rate limit API 429).
2. **Trust=0** : chaque retour d'agent → vérif diff → test ad-hoc → commit manuel par moi.
3. **Fichiers dédiés par agent** pour éviter les conflits (ex: handoff.py, group_chat.py).
4. **Relecture globale** : 2 agents supplémentaires à intervalles pour corriger incohérences et disfonctionnements logiques.
5. **Historique** : ce fichier est la source de vérité pour reprendre à tout moment.

## REPRISE (si session interrompue)
- Vérifier `git log --oneline -5` pour le dernier commit.
- Reprendre au prochain volume non commité (voir tableau ci-dessus).
- Relancer le selftest : `python -m kernel.selftest` (doit être OK (8 checks)).
