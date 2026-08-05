# RAPPORT — Branche `cursor/gaia-os-apps-fonctionnel-4a04` vs `main`

**Projet** : Gaia-Supervisor · **Branche analysée** : `cursor/gaia-os-apps-fonctionnel-4a04`
**HEAD branche** : `d776f73` · **Type** : Gaia-OS = **OS agentique** (kernel + agent Ga-ia + 11 apps)
**Date rapport** : 2026-08-02

---

## 1. Nature du projet : OS AGENTIQUE (confirmé par le code)

| Preuve dans le code | Indice agentique |
|---|---|
| `kernel/kernel.py` | « Kernel singleton Gaia-OS. Point d'accès central : services, bus, config, cycle de vie » |
| `kernel/router.py` | « Dispatch NL → skills/modules/apps. Inspiré de NFhbar/agentic_os » (vocab table) |
| `kernel/eventbus.py` | « Bus d'événements pub/sub… pattern observer des OS classiques » |
| `kernel/service.py` | `KernelService` + cycle `CREATED→INIT→MOUNT→START→RUNNING→STOP→DESTROY` |
| `kernel/gaia.py` | « Ga-ia : Agent IA du noyau… Ollama sur PC Puissance, dispatch sur Mini-PC » |
| `kernel/scheduler.py` | Ordonnanceur (timers, interval, cron-like) |
| `kernel/node.py` | Registre de nœuds cluster (architecture distribuée) |
| `kernel/vault.py` | Pipeline connaissance 3 étages (raw→wiki→output) |
| `apps/*/panel.py` (×11) | Apps montées sur le kernel, pilotées par l'agent |

→ **Conclusion** : c'est un OS agentique (agentic OS) : un noyau fait tourner un agent IA (Ga-ia) qui dispatch du langage naturel vers apps/modules/skills, avec bus, services, scheduler et cluster.

---

## 2. Diff `main` → `cursor/gaia-os-apps-fonctionnel-4a04`

**196 fichiers changés, +5497 / −79773 lignes.**

| Catégorie | Changement | Interprétation |
|---|---|---|
| `ui/` (tout) | **−79773 lignes** (activity_bar, main_window, panels/*, themes, widgets) | L'UI desktop PyQt6 de `main` est **supprimée** |
| `kernel/` (15 modules) | **+** (nouveaux) | Noyau agentique ajouté |
| `apps/` (11 apps) | **+** (nouveaux) | Apps fonctionnelles montées sur kernel |
| `supervisor.py` | modifié (−357 mix) | Adapté au nouveau boot kernel |
| `static/index.html` | **+** (277 o) | Nouvelle UI web (remplace `ui/`) |
| `tests/*` | + (smoke, network_bt_sim, review_fixes) | Tests de la nouvelle archi |
| `start_gaia.bat` | **−** | Remplacé par `scripts/launch-gaia-opal.sh` |
| `verify_opal.py`, `optimize_ping_*`, `review_*`, `triage_*` | **−** | Artefacts de session `main` purgés |

→ Réarchitecture majeure : passage de « UI desktop + serveur FastAPI » à « **kernel agentique + apps + UI web** ».

---

## 3. Paramètres Mini-PC (2e nœud) — Réel (mémoire) vs Code branche

| Paramètre | Valeur RÉELLE (ta topo 2026-07-31) | Code branche (`kernel/node.py`) | Écart / Absent |
|---|---|---|---|
| **Lien** | RJ45 câble direct **uniquement** (PAS de Wi-Fi) | `node.py` healthcheck = `ping` (ok) mais rien n'interdit le Wi-Fi | ⚠️ Aucune garde « pas de Wi-Fi » dans le code |
| **Nom nœud** | `Mini-PC` (tête Ryzen9 8845HS) | `mini-pc` (HEAD) | ✅ cohérent |
| **Rôle** | Tête : capture / face / présence / head | `NodeRole.HEAD` (capture, sensors, présence) | ✅ cohérent |
| **IP** | `10.0.0.2/24` statique | `ip="10.0.0.2"` | ✅ cohérent |
| **Passerelle** | `10.0.0.1` | non codée (le code ping juste) | ⚠️ Passerelle non modélisée |
| **Adaptateur** | « Lien direct mini pc » (Realtek 2.5GbE) | non codé | ⚠️ Absent du code |
| **Ollama** | via `OLLAMA_HOST` (0.0.0.0:11434), **PAS** `ollama serve --host` | `_check_ollama` teste `:11434/api/tags` | ✅ compatible (mais ne vérifie pas OLLAMA_HOST) |
| **vm-gaia** | **SUPPRIMÉ** de NodeRegistry (topo réel) | `vm-gaia` **réintroduit** (`ip=10.0.0.10`, rôle VM) | ❌ **CONFLIT** : code hors topo réel |
| **PC Puissance** | `10.0.0.1` (RTX 4070 Ti, Ollama+compute) | `pc-puissance` `ip=10.0.0.1`, gpu « RTX 4070 Ti 12Go » | ✅ cohérent |
| **iPhone** | Tailscale + ntfy push | non géré dans `node.py` | ⚠️ Absent (push externe) |

### 🔴 Erreurs / détails absents repérés
1. **`vm-gaia` réintroduit** dans `node.py` alors qu'il est **supprimé** de ta topo réelle → le cluster du code est en décalage avec l'infra (2 PC seulement, pas de VM).
2. **Aucune garde réseau** : le code ne force pas le lien RJ45 exclusif (un nœud sur Wi-Fi passerait le healthcheck).
3. **Passerelle / adaptateur** non modélisés → si l'IP change, le code ne sait pas la re-découvrir.
4. **iPhone/Tailscale/ntfy** non pris en compte dans le registre de nœuds.

---

## 4. Apps fonctionnelles (11)

| App | Rôle | Modules liés (probables) |
|---|---|---|
| agenda | Planning | memory_store, daily_agent |
| dreams | Illustrations rêves | gaia_dreams_image |
| files | Explorateur + RAG | files, rag_judge |
| github | PR/issues | github* |
| health | Santé système | node, energy_autonomy |
| home | Domotique | domotic, energy_autonomy |
| mail | Messagerie | email_client |
| network | Wi-Fi/BT | network, bluetooth_devices |
| studio3d | Studio 3D | gaia_3d, gaia_mesh |
| terminal | Terminal outils | kernel.tool, kernel.ipc |
| vision | Vision IA | face_engine, vision |

---

## 5. Verdict

- **C'est bien un OS agentique** (kernel + agent Ga-ia + apps + bus + scheduler + cluster).
- Réarchitecture profonde vs `main` (UI desktop supprimée, remplacée par kernel+web).
- **À corriger avant fusion** : retirer `vm-gaia` du `NodeRegistry` (topo réel = 2 PC), et ajouter la garde « lien RJ45 exclusif » + gestion passerelle.

---

## 6. Livrables générés
- `CODE_PROJET_COMPLET_cursor.md` (165 fichiers, ~1070 KB) — code + arborescence + cartographie
- `RAPPORT_cursor_vs_main.md` (ce fichier)
- Copie des 2 sur le Bureau utilisateur.
