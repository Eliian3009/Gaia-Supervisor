# Tutoriel — Ga-ia-OS / Gaia-Opal

*Validé ad-hoc le 2026-07-30 (VM cloud, mode `GAIA_NET_SIM=1`).  
Audit `python os.py audit` → **OK**. Réseau SIM → **20/20 PASS**. Apps Opal → **14/14** chargées.*

## Qu’est-ce que c’est ?

**Ga-ia-OS** est le hub central. **Gaia-Opal** est l’interface native qui regroupe les **apps**.  
Chaque app combine des outils du ToolRegistry (modules + kernel).

```
python os.py          # boot kernel + web :8001 + Opal
python os.py native   # Opal seul
python os.py audit    # Gaialyzer
GAIA_NET_SIM=1 …      # force Wi‑Fi/BT simulés (cloud / sans radio)
```

Sur ta machine Windows avec radio : laisse `GAIA_NET_SIM` non défini (backend netsh / PowerShell).

---

## Hub Opal

<img alt="Hub Gaia-Opal" src="/opt/cursor/artifacts/screenshots/01-opal-hub.png" />

- Sidebar = liste des apps (Cube, Chat, Fichiers, Terminal, Agenda, Réseau, …)
- Zone centrale = app active
- Preview à droite
- Bouton **Thème** : Claude Sepia → Gaia Crystal → Ga-ia Violet

---

## App Réseau — Wi‑Fi

<img alt="Wi-Fi scan" src="/opt/cursor/artifacts/screenshots/02b-network-wifi.png" />

| Action | Comportement validé |
|--------|---------------------|
| **Scanner** | Liste SSID + signal + sécurité (≥6 en SIM) |
| **Connecter** | Open sans mdp ; WPA → demande mdp |
| **Déconnecter** | Repasse `disconnected` |
| **Forcer** | Dialog d’avertissement obligatoire ; sans confirm → `needs_confirm` |

---

## App Réseau — Bluetooth

<img alt="Bluetooth scan" src="/opt/cursor/artifacts/screenshots/02-network-wifi-bt.png" />

| Action | Comportement validé |
|--------|---------------------|
| **Scanner** | Appareils découverts (SIM : speaker, AirPods, souris…) |
| **Appairer** | Ajoute à paired |
| **Connecter / Sync** | Connexion + sync si `sync_supported` |
| **Déconnecter** | Coupe le lien |
| **Forcer** | Même règle Trust=0 + avertissement |

---

## Autres apps validées (chargement UI)

| App | Capture | Rôle |
|-----|---------|------|
| Agenda | <img alt="Agenda" src="/opt/cursor/artifacts/screenshots/03-agenda.png" width="280" /> | CRUD local daily_agent |
| Terminal | <img alt="Terminal" src="/opt/cursor/artifacts/screenshots/04-terminal-tools.png" width="280" /> | Appel ToolRegistry |
| Santé | <img alt="Santé" src="/opt/cursor/artifacts/screenshots/05-health.png" width="280" /> | diagnose + présence |
| Voix | <img alt="Voix" src="/opt/cursor/artifacts/screenshots/06-voice.png" width="280" /> | devices + TTS |
| Vision | <img alt="Vision" src="/opt/cursor/artifacts/screenshots/07-vision.png" width="280" /> | caméras + seuil |
| Domotique | <img alt="Home" src="/opt/cursor/artifacts/screenshots/08-home.png" width="280" /> | list/toggle locaux |

Aussi : Chat, Fichiers (RAG), 3D, Rêves, GitHub, Cube.

---

## Tests de non-régression

```bash
GAIA_NET_SIM=1 python3 tests/test_network_sim.py   # 20/20
GAIA_NET_SIM=1 QT_QPA_PLATFORM=offscreen python3 -c "…"  # 14 apps
python3 os.py audit
```

Journal : `TEST_LOG.md` à la racine.
