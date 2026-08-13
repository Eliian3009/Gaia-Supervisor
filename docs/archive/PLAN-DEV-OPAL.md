# Plan — Gaia-Opal interface fonctionnelle + OS agentique

> **⚠️ DOCUMENT HISTORIQUE** — plan d'exécution branche `gaia-os-apps-fonctionnel-4a04` (14 apps).  
> **État actuel :** 21 apps · [`ETAT-PROJET.md`](ETAT-PROJET.md) · [`docs/APPS.md`](docs/APPS.md)

Référence courte du plan exécuté sur `cursor/gaia-os-apps-fonctionnel-4a04`.

## Cible (historique)

- UI primaire : `gaia_opal.py` (14 apps → **21 apps** en v1.0.0-opal)
- Entrée : `python os.py native` ; web legacy opt-in `GAIA_ALLOW_WEB=1`
- Topo : **2 nœuds RJ45** — `pc-puissance` `10.0.0.1` ↔ `mini-pc` `10.0.0.2` (pas de VM)

## Phases livrées

| Phase | Contenu |
|-------|---------|
| 0 | `kernel/node.py` 2 nœuds + ping portable + garde `rj45_only` ; ClusterIndicator Opal |
| 1 | Cube → `open_app_requested` ; PreviewPane ; status dégradé :8001 ; chat → apps |
| 2 | Network / Mail / Agenda / Health hors dump JSON + Brut toggle |
| 3a | Boot : `config`, `gaia_boot`, `agent_loop`, `auto_eval` (`_abstract=False`) |
| 3b | Chat Ollama + intents tools ; `dispatch_task` réel (tools locaux) |
| 4 | Jetons HMAC `force`/`confirm_send` ; ToolRegistry auto-path ; `GAIA_BASE` portable |
| 5 | Tests `tests/test_opal_plan.py` + smoke ; journal `TEST_LOG.md` |
| Maj1 | Kit LLM/RAG/Proxy : `Maj1/` + 7 modules ; `inject_maj1.py` **7/7 OK** |

## Commandes

```bash
python os.py native
python Maj1/inject_maj1.py
GAIA_NET_BACKEND=sim python -m pytest tests/test_opal_plan.py tests/test_network_bt_sim.py tests/test_apps_smoke.py tests/test_review_fixes.py -q
```
