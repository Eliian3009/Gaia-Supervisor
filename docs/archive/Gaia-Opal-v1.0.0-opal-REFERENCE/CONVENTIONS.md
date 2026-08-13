# Gaia-Supervisor — Conventions & Architecture (NORME COMMUNE)

Tout module Gaia suit cette norme. But : simplification des modifs/ajouts,
coherence entre co-architectes.

## 1. Bibliotheque commune — `gaia_common.py` (OBLIGATOIRE)
Tout module importe `gaia_common` pour ne RIEN dupliquer :
- `load_cfg()` / `cfg(key)`        -> UNE source de config (D:\Gaia\config\gaia.json)
- `ok(**data)` / `err(msg)`        -> UN contrat API ({ok:bool, ...})
- `ollama_chat(messages, model)`   -> UN client Ollama (format OpenAI)
- `post_json` / `get_json`         -> helpers HTTP
- `log_event(src, txt, kind)`      -> logging tolerant (learning_log)

## 2. Contrat API
Tout endpoint FastAPI retourne UN des deux :
- Succes : `{"ok": True, ...}`
- Echec   : `{"ok": False, "error": "..."}`
Jamais de dict nu. Toujours envelopper dans `ok()`/`err()` depuis gaia_common.

## 3. Config centralisee
`D:\Gaia\config\gaia.json` (schéma valide dans `gaia_common.DEFAULTS`).
Cle `ollama_base` : permet au mini-PC de pointer le noeud puissance
(ex: `http://192.168.x.y:11434`). Cle `mesh_nodes` : noeuds connus.

## 4. Modules = agents (P5)
`gaia_agents.py` orchestre 6 agents : cyber, vision, domotique, agenda,
voice, dream. Chaque agent = methode `_agent_X(text)` retournant un dict
`{ok, action, result}`. Ajouter un agent = 1 entree KEYWORDS + 1 methode
+ 1 ligne _DISPATCH + (option) endpoint /api/X.

## 5. Detournement productif (philosophie)
Gaia detourne son infra de production pour des fonctions existentielles :
`gaia_dreams.py` (reves depuis souvenirs). Un compagnon qui reve, comprends.

## 6. Verification
Pas de suite green/CI. Verification AD-HOC via `hermes-verify-*.py` dans
%TEMP% (tempfile OS-safe), nettoye apres. Resume EXPLICITE comme ad-hoc.

## 7. Build / Deploy
PyInstaller one-file `build_exe.spec --clean`. 1 seul build a la fois (2
builds paralleles -> .exe corrompu). Deploy : kill -> rename old -> copy ->
relance. Build bundlise le code disque (pas live). Verifier par lancement
reel + endpoints, pas par grep dans le .exe.

## 8. Architecture distribuee (mini-PC = tete, cette machine = puissance)
- Noeud puissance : `ollama serve --host 0.0.0.0:11434`
- Mini-PC : `gaia.json` -> `ollama_base: http://IP-puissance:11434`
- `gaia_mesh.py` : decouverte + heartbeat + bascule auto si noeud tombe
- Hors-reseau : Tailscale (lien iPhone) + ntfy (notifications push)

## 9. Nomenclature
- Modules locaux : `gaia_*.py` (gaia_common, gaia_agents, gaia_dreams,
  gaia_coder, gaia_mesh, gaia_sim)
- Endpoints : `/api/<nom>` (kebab ou snake coherent avec le module)
- Fonctions : `snake_case`. Classes : `PascalCase`.
- Pas d'import absolu fragile ; `HERE` dans sys.path au debut de chaque module.

## 10. Offline-first / Trust=0
Tout en local. Aucun secret dans le code. OAuth via QR (jamais de client_id
saisi dans Gaia). App password chiffre AES-GCM local.
