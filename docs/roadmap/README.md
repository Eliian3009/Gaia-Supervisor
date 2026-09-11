# 🗺️ ROADMAP GAIA-SUPERVISOR — 100 VOLUMES (INDEX)

> **Plan produit actif (sept. 2026) :** [`ROADMAP-DEV-2026.md`](ROADMAP-DEV-2026.md)  
> — phases 0–4, 6 surfaces, pytest 877 / rust_core 52 / gaia-network 46.  
> Hors scope long terme : [`../ROADMAP-DEFERREES.md`](../ROADMAP-DEFERREES.md).

> Index **historique de `main`** — 10 volets × 10 volumes. Non réécrit.  
> Version fichier produit : [`VERSION`](../../VERSION) = `1.0_Final`.  
> Réseau / IPs / ports (config réelle) : [../RESEAU-ET-COMM.md](../RESEAU-ET-COMM.md).  
> Les cases « FAIT » ci-dessous sont le statut **déclaré dans ces volets**, pas une mesure LAN / UI Windows de cet audit.

> 10 volets × 10 volumes | 1 thème tous les 10 volumes
> Détail complet dans chaque `volet-XX-*.md` de ce dossier.

| Volumes | Volet | Thème | Fichier | Statut |
|---------|-------|-------|---------|--------|
| 1–10 | I | Fondations & Kernel | `volet-01-fondations.md` | ✅ FAIT (10/10) |
| 11–20 | II | Orchestration Multi-Agent | `volet-02-orchestration.md` | ✅ FAIT (10/10) |
| 21–30 | III | LLM & Inférence | `volet-03-llm.md` | ✅ FAIT (10/10) |
| 31–40 | IV | UI/UX Gaia-Opal | `volet-04-ui.md` | 🔄 EN COURS (2/10) |
| 41–50 | V | Sécurité & Hardening | `volet-05-securite.md` | ⏳ |
| 51–60 | VI | Unreal Engine & 3D | `volet-06-unreal.md` | ⏳ |
| 61–70 | VII | Vision & Capture | `volet-07-vision.md` | ⏳ |
| 71–80 | VIII | Outils & Intégrations | `volet-08-outils.md` | ⏳ |
| 81–90 | IX | Déploiement & Distribution | `volet-09-deploiement.md` | ⏳ |
| 91–100 | X | Qualité, Tests & Observabilité | `volet-10-qualite.md` | ⏳ |

## Structure par volume (uniforme)
```
## Volume N — <titre>
**Objectif :** ...
**Actions :** (3–6 points concrets)
**Fichiers :** (chemins réels du repo)
**Test :** (commande ad-hoc / vérification)
**Critère :** (mesurable, exit 0)
```

## Sources & références (recherches GitHub/HuggingFace)
- **HF GAIA benchmark** (huggingface.co/gaia-benchmark) — évaluation d'agents
- **AMD gaia** (github.com/amd/gaia) — agent framework pour Ryzen AI
- **Frameworks 2026** : LangGraph / CrewAI / AutoGen — topologies supervisor/handoff/group
- **MCP + A2A** : standards d'interop agents 2026
- **Sweet spot production : 3–8 agents** ; orchestrateur > modèle choisi
- **Observabilité obligatoire** (8 % des déploiements seulement l'ont — avantage concurrentiel)
- **Pannes multi-agents** : surtout par interaction inter-agents, pas individuelles

## Priorité d'exécution suggérée (dépendances)
1. **Vol I (1–10)** : rien ne tient sans le noyau
2. **Vol III (21–30)** : LLM = cœur fonctionnel
3. **Vol II (11–20)** : orchestration (s'appuie sur I+III)
4. **Vol V (41–50)** : sécurité (déjà 31/31, à maintenir)
5. **Vol IV (31–40)** : UI (à itérer avec les autres)
6. **Vol VI–X** : 3D, vision, outils, déploiement, qualité (en continu)

> Chaque palier = 10 volumes avec validation mesurable. On valide un palier avant de passer au suivant.
