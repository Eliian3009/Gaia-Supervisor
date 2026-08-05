# 🗺️ Gaia-Opal — Feuille de route

> **⚠️ DOCUMENT HISTORIQUE** (crash EXE / chat 0 outils — résolu en v1.0.0-opal).  
> **État actuel :** [`ETAT-PROJET.md`](ETAT-PROJET.md) · build `Gaia-Opal.exe` · 21 apps · ~151 outils.

**Status historique :** .exe crashe (popup), source OK, Chat agent 0 outils en headless.

---

## 🔴 Phase 1 — Stabiliser l'EXE (bloquant)

| # | Tâche | Temps | Statut |
|---|-------|-------|--------|
| 1 | Build debug (console=true) pour voir l'erreur exacte | ~30s build | ⏳ en cours |
| 2 | Corriger le crash (missing DLL / import / data path) | 15-30min | ⏳ |
| 3 | Rebuild release (console=false) + déploiement bureau | ~1min | ⏳ |

## 🟡 Phase 2 — Rendre le Chat agent fonctionnel

| # | Tâche | Détail |
|---|-------|--------|
| 4 | Fixer l'import `kernel.tool` en mode headless/exe | 133 outils vs 0 — bug relative import |
| 5 | Connecter Ga-ia au vrai LLM (Ollama via API) | au lieu du parser mots-clés |
| 6 | Ajouter l'historique persistant des conversations | sauvegarde JSON |
| 7 | Barre de saisie multiligne + syntax highlighting | |

## 🟢 Phase 3 — Intégrer les vrais modules

| # | Module | Ce qui manque |
|---|--------|---------------|
| 8 | **📁 Fichiers** | Explorateur de fichiers réel (QTreeView du FS) |
| 9 | **📋 Agenda** | Connecter daily_agent existant |
| 10 | **🌐 Réseau** | Scanner réseau + affichage interfaces |
| 11 | **✉ Courriel** | OAuth QR + liste emails |
| 12 | **🧊 3D** | Interface CadQuery (STL preview) |
| 13 | **⚙ Terminal** | Shell intégré (QProcess) |
| 14 | **💚 Santé** | CPU/RAM/disque + serveurs |
| 15 | **🐙 GitHub** | PRs, issues via gh CLI |
| 16 | **💭 Rêves** | Interface génération onirique |

## 🔵 Phase 4 — VM + Cluster

| # | Tâche |
|---|-------|
| 17 | Vérifier si maj Nobara 44 finie |
| 18 | Installer dépendances Python sur VM (fastapi, uvicorn, etc.) |
| 19 | Lancer os.py sur VM (10.0.0.10) |
| 20 | Connecter les 3 nœuds (VM + PC + Mini-PC) |

---

### Règles
- **1 correctif à la fois** — pas de refactor global
- **Source + .exe** — les deux doivent marcher
- **Ad-hoc après chaque phase** — preuve que ça tourne
- **Language : français** — messages, code, documentation

Souhaites-tu que j'ajuste l'ordre ou les priorités ?
