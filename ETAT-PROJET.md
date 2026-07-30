# 📌 ETAT-PROJET — Ga-ia-OS / Gaia-Opal (source de vérité)

*Dernière MAJ : 2026-07-30 — hub apps Opal + Wi‑Fi/BT SIM validés.*  
*Branche de travail : `cursor/gaia-os-apps-hub-4a04` (depuis `feat/scripts-modules-mistral`).*

## Vision
**Ga-ia-OS** = application centrale. **Gaia-Opal** = shell UI.  
Les **apps** combinent les outils du ToolRegistry (~142).

## ✅ Validé (2026-07-30)
| Élément | Preuve |
|---------|--------|
| Boot OS / Gaialyzer | `os.py audit` OK |
| Opal = UI native | `os.py` → `gaia_opal.py` |
| 14 apps hub | Cube, Chat, Fichiers, Terminal, Agenda, Réseau, Courriel, 3D, Rêves, Santé, GitHub, Vision, Voix, Domotique |
| Wi‑Fi SIM | scan / connect / disconnect / force+warning — 20/20 avec BT |
| Bluetooth SIM | scan / pair / sync / connect / disconnect / force+warning |
| Screens + tuto | `docs/TUTO-GAIA-OS-OPAL.md` + artifacts screenshots |

## Architecture
```
os.py → kernel/ (boot, services, tools)
      → supervisor.py (web :8001)
      → gaia_opal.py (hub)
           └── apps/* (panels) → modules/* + ToolRegistry
```

## Backends réseau
| Env | Comportement |
|-----|--------------|
| `GAIA_NET_SIM=1` ou Linux cloud | Simulation (`state/*_sim.json`) |
| Windows + netsh | Wi‑Fi réel |
| BlueZ / Windows BT | Bluetooth réel si dispo |

## ⏳ Suite
- Brancher Mini-PC réel (10.0.0.2) pour valider backends Windows
- MCP M10 live + autonomie M14 dans supervisor
- OAuth Microsoft (bloqueur externe)
- Remplacer dataclasses « outils » par façades explicites `@tool(category=…)`

## Docs
- `FEUILLE-DE-ROUTE.md` — plan vagues
- `TOOLS-PAR-THEME.md` — inventaire outils
- `docs/TUTO-GAIA-OS-OPAL.md` — tuto + screens
- `TEST_LOG.md` — journal de vérif
- `CONVENTIONS.md` — norme (inchangée)
