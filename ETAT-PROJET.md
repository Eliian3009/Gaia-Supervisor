# 📌 ETAT-PROJET — Ga-ia OS / Gaia-Opal (source de vérité)

*Dernière MAJ : 2026-08-03 — UI web `:8001` retirée ; Opal native only.*

## Architecture

| Couche | Rôle | Entry |
|--------|------|-------|
| **Gaia-OS** | Boot kernel + services | `os.py` |
| **Gaia-Opal** | Hub UI native (14 apps) | `gaia_opal.py` (via `os.py native`) |
| **apps/** | Apps user-space | `apps/registry.py` |
| **ToolRegistry** | outils scannés | `kernel/tool.py` |
| **modules/** | Backends métier | wifi/bt, agenda, vision… |

## ✅ Livré et validé

- [x] Hub Opal native (plus de `http://127.0.0.1:8001`)
- [x] `supervisor.py` / `gaia_app.py` / smoke HTTP refusés sans `GAIA_ALLOW_WEB=1`
- [x] `Lancer-Supervisor.bat` → redirige vers Opal
- [x] Trust=0 + bench_features
- [x] Journal : `TEST_LOG.md`

## ⏳ Suite

- [ ] Validation matérielle Windows (Ollama + Wi‑Fi/BT réels)
- [ ] OAuth Microsoft (bloqueur externe)

## Preuves

Voir `TEST_LOG.md` (entrées Trust=0 + drop-web-8001).
