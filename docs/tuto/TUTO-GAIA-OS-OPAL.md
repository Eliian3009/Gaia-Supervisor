# Tutoriel — Gaia-OS / Gaia-Opal

> ⚠ **Document obsolète (v1.0.0-opal).** Captures pré-v4 supprimées du dépôt.  
> Utilisez plutôt :  
> - [**TUTO-FONCTIONNEMENT.md**](TUTO-FONCTIONNEMENT.md) — tutoriel illustré v1.2  
> - [**MODE-NOVICE.md**](MODE-NOVICE.md) — pas à pas mode simple  
> - Captures actuelles : [`screenshots/`](screenshots/) · [`validation/screenshots/`](../validation/screenshots/)  
> - PDF : `docs/presentation/exports/Gaia-Opal-Presentation-Ergonomie.pdf`

*Archivé — validé SIM 2026-07-30 · MAJ 2026-08-04 — 21 apps, v1.0.0-opal.*

**Gaia-OS** = noyau (boot, ToolRegistry, cluster). **Gaia-Opal** = interface native 21 apps, **sans web** par défaut.

**Cluster** : 2 PC RJ45 — Puissance `10.0.0.1` ↔ Mini-PC `10.0.0.2`.

### Lancement

```bat
Lancer-GaiaOpal.bat
rem ou
python os.py native
rem ou (dev)
python gaia_opal.py
```

### Tests GUI

```bat
Lancer-Tests-GUI.bat
```

Autopilot (policy autonomous) :
- App **Autopilot** ou chat `autopilot on` / `goal <texte>`
- Kill-switch : `autopilot kill` ou env `GAIA_AUTOPILOT=0`
- Chat/Terminal manuels restent Trust=0 ; seules les actions du chemin `agent_loop` bypassent les confirms

Intégrations : voir `docs/INTEGRATIONS.md` (Pi, RuView, Openship oblien, CRG, ADHD, Orca, OmniRoute local, mattpocock, WorldMonitor, ai-agent-book).

Backend réseau : auto `windows` (Mini-PC) ou `sim` (VM/cloud). Forcer : `GAIA_NET_BACKEND=sim`.
Force Wi‑Fi / envoi mail (manuel) : confirmation UI + jeton HMAC Trust=0.

Cube : clic face/raccourci → ouvre l’app Opal.
Chat : `scan wifi`, `cluster`, `skills`, `adhd on`, `autopilot on`, ou NL via Ollama si disponible.

---

## 1. Hub Gaia-Opal (Cube)

*Capture archivée — voir [`screenshots/04-fenetre-mode-expert.png`](screenshots/04-fenetre-mode-expert.png) (Orange Rouille v1.2).*

- Sidebar = **21 apps** : Cube, Chat, Autopilot, Skills, Code Graph, Deploy, Sense, World, Fleet, Fichiers, Terminal, Agenda, **Réseau**, Courriel, 3D, Rêves, Santé, GitHub, Vision, Voix, Maison.
- Thème par défaut : **Orange Rouille** (8 thèmes commutables via la sidebar).
- Colonne droite = **état permanent** (`status_column`) : CPU, cluster, Wi‑Fi/BT, périphériques.

**Validé** : 21/21 panneaux construits (tests : `Lancer-Tests-GUI.bat`).

---

## 2. App Réseau — Wi‑Fi

*Capture : [`../validation/screenshots/network.png`](../validation/screenshots/network.png)*

| Action | Comportement validé |
|--------|---------------------|
| **Scanner** | Liste SSID + signal + sécurité (GaiaHome, Freebox, Guest-Open…) |
| **Connecter** | Demande mot de passe si WPA ; Open sans mdp |
| **Déconnecter** | Coupe la session active |
| **Forcer (avertissement)** | Contourne garde-fous (SSID inconnu / mdp manquant) **uniquement** après confirmation dialog |

Trust=0 : pas d’action silencieuse. Sans force, WPA sans mdp → `needs_confirm`.

---

## 3. App Réseau — Bluetooth

*Capture : [`../validation/screenshots/network.png`](../validation/screenshots/network.png)*

| Action | Comportement validé |
|--------|---------------------|
| **Scanner** | Appareils (AirPods, speaker, buds, souris, band…) |
| **Appairer** | Pair ; si déjà pairé / inconnu → confirm ou force |
| **Sync** | Sync si supporté ; sinon force+warning |
| **Connecter / Déconnecter** | Session BT |
| **Forcer** | Même logique que Wi‑Fi (dialog Warning) |

---

## 4. Agenda

*Capture : [`../validation/screenshots/agenda.png`](../validation/screenshots/agenda.png)*

- Liste / ajout / toggle / suppression via `daily_agent` + overview `smart_agenda`.
- Données locales Trust=0.

---

## 5. Terminal (outils)

*Capture : [`../validation/screenshots/terminal.png`](../validation/screenshots/terminal.png)*

- Appel direct de n’importe quel outil du ToolRegistry (nom + args JSON).
- Utile pour tester une API avant d’en faire une app dédiée.

---

## 6. Santé

*Capture : [`../validation/screenshots/health.png`](../validation/screenshots/health.png)*

- Diagnostic matériel (`diagnose`) + présence + télémétrie si dispo.
- Mode dégradé OK si un module manque.

---

## 7. Voix / Vision / Maison

*Captures : [`voice`](../validation/screenshots/voice.png) · [`vision`](../validation/screenshots/vision.png) · [`home`](../validation/screenshots/home.png)*

- **Voix** : micros/enceintes + TTS (`speak`).
- **Vision** : caméras + seuil facial + statut présence.
- **Maison** : `list_devices` / `toggle` (stub offline si pas de contrôleur).

---

## 8. Autres apps approuvées (smoke UI)

| App | Capture | Outils clés |
|-----|---------|-------------|
| Rêves | [`dreams.png`](../validation/screenshots/dreams.png) | `dream_cycle`, `illustrate` |
| 3D | [`studio3d.png`](../validation/screenshots/studio3d.png) | `generate` (CadQuery optionnel) |
| Courriel | [`mail.png`](../validation/screenshots/mail.png) | `draft` + `confirm_send` (confirmation humaine) |
| Fichiers | [`files.png`](../validation/screenshots/files.png) | RAG `query` + snapshots |
| GitHub | [`github.png`](../validation/screenshots/github.png) | `search_repos` / `repo_info` |
| Chat | [`chat.png`](../validation/screenshots/chat.png) | ToolRegistry conversationnel |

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
