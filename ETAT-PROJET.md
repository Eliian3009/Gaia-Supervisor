# 📌 ETAT-PROJET — Ga-ia OS / Gaia-Opal (source de vérité)

*Dernière MAJ : 2026-07-30 — hub apps validé en SIM (cloud) + docs/tuto.*

## Architecture

| Couche | Rôle | Entry |
|--------|------|-------|
| **Gaia-OS** | Boot kernel + services | `os.py` |
| **Gaia-Opal** | Hub UI native (14 apps) | `gaia_opal.py` (via `os.py native`) |
| **apps/** | Apps user-space | `apps/registry.py` |
| **ToolRegistry** | 136 outils scannés | `kernel/tool.py` |
| **modules/** | Backends métier | wifi/bt, agenda, vision… |

## ✅ Livré et validé (2026-07-30)

- [x] Hub Opal 14 apps (Cube, Chat, Fichiers, Terminal, Agenda, Réseau, Courriel, 3D, Rêves, Santé, GitHub, Vision, Voix, Maison)
- [x] Wi‑Fi : scan / connect / disconnect + **force avec avertissement**
- [x] Bluetooth : scan / pair / sync / connect / disconnect + **force avec avertissement**
- [x] Backend auto `windows` | `sim` (`GAIA_NET_BACKEND`)
- [x] Norme `gaia_common.ok/err`, Trust=0
- [x] Tests : `tests/test_network_bt_sim.py` + `tests/test_apps_smoke.py` (4/4)
- [x] Tuto screens : `docs/tuto/TUTO-GAIA-OS-OPAL.md`
- [x] Journal : `TEST_LOG.md`

## ⏳ Suite

- [ ] Validation matérielle Mini-PC (backend `windows` réel) — cloud ne joint pas 10.0.0.2
- [ ] OAuth Microsoft (bloqueur externe)
- [ ] Brancher MCP / autonomie (M10/M14) dans des apps Opal dédiées
- [ ] Preview pane dynamique (sélection liste → détail)

## Preuves

Voir `TEST_LOG.md` entrée `validation-finale-os-opal-sim` et captures `/opt/cursor/artifacts/screenshots/`.
