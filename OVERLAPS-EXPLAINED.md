# Chevauchements Officiels Gaia-Opal v100→v500

## 1. v151‑v210 ∩ v201‑v230 (10 volumes : v201‑v210)
**Pourquoi** : Les `routing_profiles` dans `gaia.json` incluent des couches sécurité (Trust=0, audit).
**Exemples** : v201 (multi_llm_orchestrator), v202‑v210 (routing profiles with security).
**Tag** : `cross-branch: security-orchestration`

## 2. v201‑v230 ∩ v223‑v244 (8 volumes : v224‑v230)
**Pourquoi** : `network_sweep.py` et `wifi_force_recovery.py` utilisés par `multi_llm_orchestrator.py` pour routing dynamique.
**Exemples** : v224 (network_sweep), v225‑v230 (mobile sync, agenda).
**Tag** : `cross-branch: orchestration-network`

## 3. v223‑v244 ∩ v240‑v245 (5 volumes : v240‑v244)
**Pourquoi** : `dashboard_families.py` et `family_report.py` regroupent fonctions réseau/sécurité.
**Exemples** : v240 (dashboard), v241 (family_report), v242‑v244.
**Tag** : `cross-branch: dashboard-aggregation`

## 4. v301‑v400 ∩ v400‑v500 (1 volume : v400)
**Pourquoi** : Point de transition entre roadmaps conformité et déploiement.
**Action** : Tag `transition: v400-gate`, considérer v400 comme version de liaison.