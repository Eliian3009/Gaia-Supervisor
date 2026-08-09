# Gaia-OS — Conventions & architecture (NORME COMMUNE)

*Toute modification Gaia suit cette norme. v1.0.0-opal — UI native `gaia_opal.py`, 21 apps.*

## 1. Bibliothèque commune — `core/gaia_common.py` (OBLIGATOIRE)

Tout module importe `gaia_common` :

| API | Rôle |
|-----|------|
| `load_cfg()` / `cfg(key)` | Config unique `{GAIA_BASE}/config/gaia.json` |
| `GAIA_BASE` | Racine données (env `GAIA_BASE` ou détection auto) |
| `ok(**data)` / `err(msg)` | Contrat API `{"ok": bool, ...}` |
| `ollama_chat(messages, model)` | Client Ollama format OpenAI |
| `post_json` / `get_json` | Helpers HTTP |
| `log_event(src, txt, kind)` | Logging tolerant |

**Ne pas** coder `D:\Gaia` en dur — utiliser `gc.GAIA_BASE` ou `gc.cfg("base")`.

## 2. Entry points (v1.0)

| Fichier | Usage |
|---------|-------|
| `gaia_opal.py` | UI native — **entry point principal** |
| `os.py native` | Boot kernel + lance `gaia_opal.py` |
| `supervisor.py` | Web legacy — **uniquement** si `GAIA_ALLOW_WEB=1` |
| `bootstrap.py` | **Premier import** — injecte `core/`, `modules/` dans `sys.path` |

Ne pas ajouter `kernel/` au `PYTHONPATH` (conflit `kernel/kernel.py`).

## 3. Applications UI

- Registre : `apps/registry.py` — **21** `AppSpec`
- Panneaux : `apps/*/panel.py` héritent de `apps/base.BaseAppPanel`
- Outils : `call_tool(name, **kwargs)` → ToolRegistry

## 4. Contrat API (endpoints web legacy)

Succès : `{"ok": True, ...}` · Échec : `{"ok": False, "error": "..."}`

## 5. Config centralisée

Schéma : `gaia_common.DEFAULTS`. Clés réseau : `ollama_base`, `mesh_nodes`, `node_pc_ip`, `node_minipc_ip`.

## 6. Trust=0

Actions sortantes → confirmation UI + `core/confirm_tokens.py`. Exception : chemin Autopilot (`agent_loop`) avec kill-switch `GAIA_AUTOPILOT=0`.

## 7. Build / deploy

| Artefact | Commande |
|----------|----------|
| EXE | `pyinstaller build_opal.spec --noconfirm --clean` → `dist/Gaia-Opal-<version>/Gaia-Opal-<version>.exe` |
| MSI | `iscc installer\gaia_opal.iss` |

Un seul build PyInstaller à la fois. Vérifier par lancement réel.

## 8. Architecture distribuée (RJ45)

- Puissance : `ollama serve --host 0.0.0.0:11434`
- Mini-PC : `gaia.json` → `ollama_base: http://10.0.0.1:11434`
- `kernel/node.py` : ping, `rj45_only`

## 9. Nomenclature

- Modules métier : `modules/*.py` ou `gaia_*.py` legacy
- Endpoints web : `/api/<nom>`
- `snake_case` fonctions · `PascalCase` classes
- UI française — accents corrects dans les chaînes utilisateur

## 10. Vérification

```bat
python scripts/review_loop.py
Lancer-Tests-GUI.bat
python os.py audit
```

Journal : `TEST_LOG.md` · Rapport : `REVIEW-BOUCLE-latest.md`

## 11. Legacy (ne pas étendre)

`gaia_app.py`, `gaia_opal_panels.py`, `ui/main_window.py` — **retirés v1.2** · voir `docs/LEGACY.md`.
