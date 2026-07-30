# Tutoriel — Ga-ia OS / Gaia-Opal

*Validé le 2026-07-30 (backend SIM cloud). Fonctionnalités ci-dessous = **approuvées** par batterie de tests.*

Ga-ia OS est le **hub central**. Gaia-Opal est l’interface native qui héberge les apps.
Chaque app combine des outils du ToolRegistry (136 outils scannés).

Lancement :
```bash
# Hub complet (web + Opal)
python os.py start

# UI seule
python gaia_opal.py
# ou
python os.py native
```

Backend réseau : auto `windows` (Mini-PC) ou `sim` (VM/cloud). Forcer : `GAIA_NET_BACKEND=sim`.

---

## 1. Hub Gaia-Opal (Cube)

<img alt="Hub Gaia-Opal Cube" src="/opt/cursor/artifacts/screenshots/01-opal-hub.png" />

- Sidebar = toutes les apps (Cube, Chat, Fichiers, Terminal, Agenda, **Réseau**, Courriel, 3D, Rêves, Santé, GitHub, Vision, Voix, Maison).
- Thèmes commutables : Claude Sepia · Gaia Crystal · Ga-ia Violet.
- Preview à droite pour aperçu contextuel.

**Approuvé** : 14/14 panneaux construits sans Placeholder.

---

## 2. App Réseau — Wi‑Fi

<img alt="Réseau Wi-Fi" src="/opt/cursor/artifacts/screenshots/02-network-wifi.png" />

| Action | Comportement validé |
|--------|---------------------|
| **Scanner** | Liste SSID + signal + sécurité (GaiaHome, Freebox, Guest-Open…) |
| **Connecter** | Demande mot de passe si WPA ; Open sans mdp |
| **Déconnecter** | Coupe la session active |
| **Forcer (avertissement)** | Contourne garde-fous (SSID inconnu / mdp manquant) **uniquement** après confirmation dialog |

Trust=0 : pas d’action silencieuse. Sans force, WPA sans mdp → `needs_confirm`.

---

## 3. App Réseau — Bluetooth

<img alt="Réseau Bluetooth" src="/opt/cursor/artifacts/screenshots/02b-network-bluetooth.png" />

| Action | Comportement validé |
|--------|---------------------|
| **Scanner** | Appareils (AirPods, speaker, buds, souris, band…) |
| **Appairer** | Pair ; si déjà pairé / inconnu → confirm ou force |
| **Sync** | Sync si supporté ; sinon force+warning |
| **Connecter / Déconnecter** | Session BT |
| **Forcer** | Même logique que Wi‑Fi (dialog Warning) |

---

## 4. Agenda

<img alt="Agenda" src="/opt/cursor/artifacts/screenshots/03-agenda.png" />

- Liste / ajout / toggle / suppression via `daily_agent` + overview `smart_agenda`.
- Données locales Trust=0.

---

## 5. Terminal (outils)

<img alt="Terminal" src="/opt/cursor/artifacts/screenshots/04-terminal.png" />

- Appel direct de n’importe quel outil du ToolRegistry (nom + args JSON).
- Utile pour tester une API avant d’en faire une app dédiée.

---

## 6. Santé

<img alt="Santé" src="/opt/cursor/artifacts/screenshots/05-health.png" />

- Diagnostic matériel (`diagnose`) + présence + télémétrie si dispo.
- Mode dégradé OK si un module manque.

---

## 7. Voix / Vision / Maison

<img alt="Voix" src="/opt/cursor/artifacts/screenshots/06-voice.png" />
<img alt="Vision" src="/opt/cursor/artifacts/screenshots/07-vision.png" />
<img alt="Maison" src="/opt/cursor/artifacts/screenshots/08-home.png" />

- **Voix** : micros/enceintes + TTS (`speak`).
- **Vision** : caméras + seuil facial + statut présence.
- **Maison** : `list_devices` / `toggle` (stub offline si pas de contrôleur).

---

## 8. Autres apps approuvées (smoke UI)

| App | Capture | Outils clés |
|-----|---------|-------------|
| Rêves | `09-dreams.png` | `dream_cycle`, `illustrate` |
| 3D | `10-studio3d.png` | `generate` (CadQuery optionnel) |
| Courriel | `11-mail.png` | `draft` + `confirm_send` (confirmation humaine) |
| Fichiers | `12-files.png` | RAG `query` + snapshots |
| GitHub | `13-github.png` | `search_repos` / `repo_info` |
| Chat | `14-chat.png` | ToolRegistry conversationnel |

---

## Matrice validation (extrait)

| Test | Résultat |
|------|----------|
| wifi_scan sim | PASS |
| wifi_connect needs_confirm | PASS |
| wifi_connect + password | PASS |
| wifi_force + warning | PASS |
| wifi_disconnect | PASS |
| bt_scan / pair / sync / connect / disconnect | PASS |
| 14 apps Opal build+refresh | PASS |
| pytest network+apps | 4/4 PASS |
| ToolRegistry wifi_* + bt_* | PASS (136 outils) |

Détail : `TEST_LOG.md` à la racine.

---

## Sur le Mini-PC (matériel réel)

1. Brancher le nœud sur le LAN RJ45 / Wi‑Fi Windows.
2. Lancer `python os.py native` (sans `GAIA_NET_BACKEND=sim`).
3. Backend auto → `windows` (netsh / Get-PnpDevice).
4. Même UI, mêmes boutons ; forçage toujours avec avertissement.
