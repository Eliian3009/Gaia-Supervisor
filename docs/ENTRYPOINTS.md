# Entrypoints Gaia (PC local) — UI native uniquement

## Recommandé

```
Lancer-GaiaOpal-Avec-Ollama.bat
→ Ensure-Ollama.ps1 puis os.py native → gaia_opal.py
```

Équivalent :

```
python os.py native
python os.py          # = native (plus de serveur web)
```

## Lanceurs historiques (redirigent vers Opal)

| Fichier | Comportement sur cette branche |
|---------|--------------------------------|
| `Lancer-GaiaOpal.bat` | Opal natif (Ollama déjà up) |
| `Lancer-Supervisor.bat` | Redirige vers Opal (`:8001` désactivé) |
| `GaiaCurds.bat` | Redirige vers Opal (voir note ci-dessous) |

## Serveur web `:8001` RETIRÉ

`supervisor.py` / `gaia_app.py` refusent de démarrer sans escape.

Escape **dev only** : `GAIA_ALLOW_WEB=1` (non supporté en usage normal).

## MCP (optionnel, séparé)

```
python -m modules.mcp_server   # port 8765 (mcp_port), PAS 8001
```

## Règles imports

1. `import bootstrap` en premier (sys.path: repo, core/, modules/)
2. Ne JAMAIS ajouter `kernel/` au PYTHONPATH (ombre `kernel/kernel.py`)
3. `apps/base.py::_ensure_kernel_package()` retire `kernel/` du path
4. Un seul boot kernel: via `os.py native`

## Interdits

- Lancer `supervisor.py` / `:8001` en usage normal
- PYTHONPATH contenant `.../kernel`
- Imports flat `import kernel` depuis un cwd qui ajoute `kernel/` au path

## Trust=0 — jetons HMAC

| Item | Action | Token | État |
|---|---|---|---|
| Mail draft | `draft()` | non (jeton après UI Yes) | Livré |
| Mail envoi | `confirm_send(draft_id)` | `confirm_token` HMAC | Livré |
| Wi-Fi force | `wifi_connect(..., force=True)` | `confirm_token` HMAC | Livré |
| BT force | `bt_*(..., force=True)` | `confirm_token` HMAC | Livré |
| Terminal outils mutatifs | `force` / `confirm_send` / `module.function` | bloqué | Livré |
| OAuth stockage | `_store_token()` | fail-closed | Livré |

Module central : `core/confirm_tokens.py` (HMAC single-use, TTL 300s).

---

### Note merge Maj1 (conflit d’intention)

Sur `Maj1`, `GaiaCurds.bat` lance `supervisor.py` et ouvre `http://127.0.0.1:8001`.
Cette PR conserve le chemin **Opal natif** (retrait `:8001`). `GaiaCurds.bat` est donc
redirigé vers `Lancer-GaiaOpal-Avec-Ollama.bat`. Si le produit doit à nouveau
recommander l’UI web, il faudra une décision explicite (et adapter les tests
`tests/test_no_web_8001.py`).
