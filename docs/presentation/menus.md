# 📋 Présentation des Menus — Gaia-Opal

---

## 🏠 MODE NOVICE — `ui/novice_home.py`

### Vue d'ensemble
```
┌────────────────────────────────────────────────────────────────────┐
│ 🧊 Ga-ia                              v1.0_Final    [Simple|Expert] │
├────────────────────────────────────────────────────────────────────┤
│ 😊 Détendu | 🎯 Focus | 🌟 Inspiré | 💼 Pro | 🎮 Fun              │
├────────────────────────────────────────────────────────────────────┤
│ 💬 Chat | 📷 Vision | 🎤 Voix | 📅 Agenda | 🌐 Réseau              │
├────────────────────────────────────────────────────────────────────┤
│                                                                    │
│  ┌──────────────────────────────────────┐  ┌──────────────────┐   │
│  │ 🧊 Ga-ia                            │  │ 📷 Caméra & 🎤   │   │
│  │ Bonjour, je suis Ga-ia...           │  │ [Aperçu caméra]  │   │
│  │                                      │  │                  │   │
│  │ 💭 Réflexion                         │  │ [📷 Activer]     │   │
│  │ Je comprends que vous voulez...      │  │ [🎤 Activer]     │   │
│  │                                      │  │                  │   │
│  │ 🧊 Ga-ia                            │  │ Micro actif      │   │
│  │ Voici ce que je propose...           │  │ ▁▂▃▅▇▅▃▂▁      │   │
│  │                                      │  │                  │   │
│  │ ┌─────────────────────────────────┐ │  │                  │   │
│  │ │ Bonjour, comment puis-je vous   │ │  │                  │   │
│  │ │ aider aujourd'hui ?         [→] │ │  │                  │   │
│  │ └─────────────────────────────────┘ │  │                  │   │
│  └──────────────────────────────────────┘  └──────────────────┘   │
├────────────────────────────────────────────────────────────────────┤
│ 💬 | 📅 | 🌐 | 🎨 | 🔍 | ⚙️ | 🎮 | 📊                           │
└────────────────────────────────────────────────────────────────────┘
```

### Éléments du menu novice

| Élément | Description | Fichier |
|---------|-------------|---------|
| **Header** | Logo Ga-ia, version, switch mode, autopilot | `novice_home.py` |
| **Ambiances** | 5 boutons (Détendu, Focus, Inspiré, Pro, Fun) | `companion_vibes.py` |
| **Accès rapide** | 5 groupes (Chat, Vision, Voix, Agenda, Réseau) | `module_ergonomics.py` |
| **Zone chat** | Bulles conversationnelles (user, agent, réflexion) | `ChatBubble` |
| **Suggestions** | Chips cliquables (4 suggestions selon ambiance) | `novice_home.py` |
| **Input** | Champ texte + bouton Envoyer (make_send_button) | `novice_home.py` |
| **MediaBar** | Caméra + Micro + Toggle vue | `media_bar.py` |
| **InsightRail** | Modèles + monitoring matériel | `insight_rail.py` |

---

## ⚙️ MODE EXPERT — `ui/expert_shell.py`

### Vue d'ensemble
```
┌─────────────────────────────────────────────────────────────────────────────────┐
│ 🤖 Agents | [Ga-ia ▼] | 📷 | [🎨 Thème] | Auto [●] | [Chat] [Monitor] [Operate] [Compose] | v1.0 │
├─────────────────────────────────────────────────────────────────────────────────┤
│ [Ga-ia] [Création] [Connexion] [Quotidien] [Paramètres]                          │
├─────────────────────────────────────────────────────────────────────────────────┤
│ [💬 Chat] [📷 Vision] [🎤 Voix] [📅 Agenda] [🌐 Réseau] [🎨 Création] [📝 Notes] │
├───────────────────────────────────┬───────────────────────────────┬─────────────┤
│                                   │                               │ ⚡ Statut   │
│  Module courant                   │  Module courant               │ 💻 Hardware │
│  (lazy-load)                      │  (lazy-load)                  │ 🧠 Modèles  │
│                                   │                               │             │
│  ┌─────────────────────────────┐ │ ┌─────────────────────────────┐ │ Uptime     │
│  │                             │ │ │                             │ │ CPU/RAM    │
│  │  Contenu du panneau         │ │ │  Contenu du panneau         │ │ GPU/NPU    │
│  │                             │ │ │                             │ │ VRAM       │
│  │                             │ │ │                             │ │             │
│  └─────────────────────────────┘ │ └─────────────────────────────┘ │             │
│                                   │                               │             │
├───────────────────────────────────┴───────────────────────────────┴─────────────┤
│ 🔍 Recherche globale (Ctrl+K)                                                   │
└─────────────────────────────────────────────────────────────────────────────────┘
```

### Éléments du menu expert

| Élément | Description | Fichier |
|---------|-------------|---------|
| **ShellHeader** | En-tête unifié (agents, thème, autopilot, surface mode) | `shell_chrome.py` |
| **NavTwoTier** | Navigation 2 niveaux (Ligne1 fixe + Ligne2 contextuelle) | `nav_two_tier.py` |
| **ModuleChipBar** | Chips modules (filtrés par agent) | `shell_chrome.py` |
| **SkinSelector** | Sélecteur 5 skins (chat-first, hub-tuiles, etc.) | `skin_selector.py` |
| **SurfaceStack** | Pile de surfaces (Chat/Monitor/Operate/Compose) | `surface_views.py` |
| **StatusColumn** | Colonne statut (CPU/RAM/GPU/NPU/VRAM) | `status_column.py` |
| **LiveCreations** | Galerie créations (tiroir) | `live_creations.py` |
| **InsightRail** | Rail insight (modèles + monitoring) | `insight_rail.py` |

---

## 🎨 LES 5 SKINS — `ui/skin_selector.py` + `ui/skin_layouts.py`

| Skin | Description | Thème associé |
|------|-------------|---------------|
| **💬 Chat d'abord** | Chat plein écran, widgets en overlay | Gaia Crystal (vert) |
| **◼ Hubs en tuiles** | Grille de modules en tuiles | Gaia Friendly (bleu) |
| **│ Rail contextuel** | Rail latéral avec navigation contextuelle | Orange Rouille (ambre) |
| **⋯ Onglets + recherche** | Onglets horizontaux + barre de recherche | Ga-ia Violet (violet) |
| **↓ Flux unique** | Flux vertical unique, pas de sidebar | Opal Pro (teal) |

---

## 📱 LES 32 PANNEAUX — `apps/*/panel.py`

### Ga-ia Hub (Accueil)
| Panneau | Icône | Description | Fichier |
|---------|-------|-------------|---------|
| **Ga-ia Hub** | 🧊 | Accueil principal | `apps/gaia_hub/panel.py` |
| **Chat** | 💬 | Conversation avec Ga-ia | `apps/gaia_hub/panel.py` |
| **Autopilot** | 🤖 | Agent autonome | `apps/autopilot/panel.py` |

### Création
| Panneau | Icône | Description | Fichier |
|---------|-------|-------------|---------|
| **Création Hub** | 🎨 | Atelier de création | `apps/creation_hub/panel.py` |
| **Images** | 🖼️ | Génération d'images | `apps/imagegen/panel.py |
| **Studio 3D** | 🎭 | Modélisation 3D | `apps/studio3d/panel.py |
| **Rêves** | 🌙 | Génération de scénarios | `apps/dreams/panel.py |

### Connexion
| Panneau | Icône | Description | Fichier |
|---------|-------|-------------|---------|
| **Connexion Hub** | 🔗 | Centre de connexion | `apps/connection_hub/panel.py |
| **Réseau** | 🌐 | Réseau, appareils, scan | `apps/network/panel.py |
| **Déploiement** | 🚀 | Déploiement de modèles | `apps/deploy/panel.py |

### Quotidien
| Panneau | Icône | Description | Fichier |
|---------|-------|-------------|---------|
| **Agenda** | 📅 | Calendrier et rappels | `apps/agenda/panel.py |
| **Courriel** | 📧 | Envoi/réception mails | `apps/mail/panel.py |
| **Notes** | 📝 | Prise de notes | `apps/notes/panel.py |
| **Contacts** | 👥 | Gestion contacts | `apps/contacts/panel.py |
| **Fichiers** | 📁 | Explorateur fichiers | `apps/files/panel.py |

### Paramètres
| Panneau | Icône | Description | Fichier |
|---------|-------|-------------|---------|
| **Paramètres** | ⚙️ | Configuration | `apps/settings/panel.py |
| **Sécurité** | 🔒 | Audit sécurité | `apps/settings/panel.py |
| **Plugins** | 🧩 | Gestion plugins | `apps/plugins/panel.py |
| **Santé** | 💊 | Santé système | `apps/health/panel.py |

### Média
| Panneau | Icône | Description | Fichier |
|---------|-------|-------------|---------|
| **Vision** | 👁️ | Caméra + reconnaissance | `apps/vision/panel.py |
| **Voix** | 🎤 | ASR + TTS | `apps/voice/panel.py |
| **Monde** | 🌍 | Monitoring monde | `apps/world/panel.py |

### Développement
| Panneau | Icône | Description | Fichier |
|---------|-------|-------------|---------|
| **CodeGraph** | 📊 | Analyse de code | `apps/codegraph/panel.py |
| **Terminal** | 💻 | Terminal intégré | `apps/terminal/panel.py |
| **GitHub** | 🐙 | Intégration GitHub | `apps/github/panel.py |
| **Skills Hub** | 📚 | Centre de compétences | `apps/skills_hub/panel.py |
| **Connaissances** | 🧠 | Base de connaissances | `apps/knowledge/panel.py |
| **Sens** | 📡 | Capteurs et données | `apps/sense/panel.py |
| **Flotte** | 🚗 | Gestion flotte | `apps/fleet/panel.py |
| **Unreal** | 🎮 | Bridge Unreal Engine | `apps/unreal/panel.py |
| **Maison** | 🏠 | Domotique | `apps/home/panel.py |
| **Système** | 🖥️ | Infos système | `apps/system_panel/panel.py |

---

## 🎛️ BARRES DE CONTRÔLE — `ui/controls.py`

### ModeSwitch (Simple ↔ Expert)
```
┌───────────────────┐
│  🧊 Simple  │  ⚙ Expert  │
└───────────────────┘
```

### ToggleSwitch (On/Off)
```
┌─────────┐
│  ●────  │  ON
│  ────●  │  OFF
└─────────┘
```

---

## 🔍 RECHERCHE GLOBALE — `ui/global_search.py`

```
┌─────────────────────────────────────────┐
│ 🔍 Rechercher un module, un outil…      │
├─────────────────────────────────────────┤
│ 💬 Chat          Conversation avec Ga-ia │
│ 📷 Vision        Caméra + reconnaissance │
│ 🎤 Voix          Reconnaissance vocale   │
│ 📅 Agenda        Calendrier et rappels   │
│ 🌐 Réseau        Pare-feu, appareils     │
│ 📧 Courriel      Envoi/réception mails   │
│ 🎨 Création      Génération d'images     │
│ 📝 Notes         Prise de notes rapide   │
│ ⚙️ Paramètres    Configuration de Ga-ia  │
│ 🔒 Sécurité      Audit et sécurité       │
└─────────────────────────────────────────┘
```

---

## 📊 HEALTH WIDGET — `ui/health_widget.py`

```
┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐
│ 🧠 CPU │ │ 💾 RAM │ │ 💿 Disque│ │ 🌐 Réseau│
│  45 %  │ │  62 %  │ │  78 %  │ │  23 %  │
│ ████░░ │ │ █████░ │ │ ██████│ │ ██░░░░ │
└────────┘ └────────┘ └────────┘ └────────┘
```

---

## 📡 INSIGHT RAIL — `ui/insight_rail.py`

```
┌─────────────┐
│ 🧠 Modèles   │
│ qwen3:14b   │
│ qwen3:8b    │
│ gemma4:7b   │
├─────────────┤
│ 💻 Hardware  │
│ CPU: 45%    │
│ RAM: 62%    │
│ GPU: 38%    │
│ VRAM: 4.2Go │
│ NPU: --     │
├─────────────┤
│ ⏱️ Uptime    │
│ 2j 14h 32m  │
└─────────────┘
```

---

## 📷 MEDIA BAR — `ui/media_bar.py`

```
┌─────────────────┐
│ 📷 Caméra & 🎤   │
├─────────────────┤
│ [Aperçu caméra]  │
│                  │
├─────────────────┤
│ [📷 Activer]     │
│ [🎤 Activer]     │
│ [↔ Cam/Mic]      │
│ [🔇 Couper son]  │
├─────────────────┤
│ Prêt             │
└─────────────────┘
```

---

## 🎨 THÈMES — `ui/themes.py`

| Thème | Couleur | Usage |
|-------|---------|-------|
| **Claude Sepia** | Brun chaud, bleu doux | Contraste renforcé |
| **Gaia Crystal** | Bleu profond, vert crystalin | Contraste renforcé |
| **Ga-ia Violet** | Violet profond, mauve | Contraste renforcé |
| **Gaia Retro 70** | Orange fané, brun rouille | Ambiance 70/80 |
| **Gaia Minimal** | Sombre épuré | Chat-first |
| **Orange Rouille** | Cuivre poli, ambre | Wasteland (défaut) |
| **Gaia Friendly** | Clair, contraste élevé | WCAG AA |
| **Opal Pro** | Graphite moderne, teal | Professionnel |
| **Opal Light** | Clair pro, teal profond | Professionnel clair |

---

## 🧭 NAVIGATION 2 NIVEAUX — `ui/nav_two_tier.py`

```
Ligne 1 (fixe) :  [Ga-ia] [Création] [Connexion] [Quotidien] [Paramètres]
Ligne 2 (contextuelle) :
  - Ga-ia sélectionné : [Chat] [Hub] [Autopilot]
  - Création sélectionné : [Images] [Studio 3D] [Rêves]
  - Connexion sélectionné : [Réseau] [Déploiement]
  - Quotidien sélectionné : [Agenda] [Courriel] [Notes]
  - Paramètres sélectionné : [Sécurité] [Plugins]
```

---

## 🔔 DRAWERS (Tiroirs) — `ui/expert_shell.py`

| Drawer | Déclencheur | Contenu |
|--------|-------------|---------|
| **Status** | Bouton ⚡ dans header | CPU/RAM/GPU/NPU/VRAM/Uptime |
| **Créations** | Bouton 🎨 dans header | Galerie des créations |
| **Média** | Bouton 📷 dans header | Caméra + Micro |

---

## 🧩 WIDGETS COMMUNS — `ui/`

| Widget | Description | Fichier |
|--------|-------------|---------|
| **MetricCard** | Carte métrique avec barre | `health_widget.py` |
| **SearchResult** | Résultat de recherche cliquable | `global_search.py` |
| **ChatBubble** | Bulle conversationnelle | `novice_home.py` |
| **AmberGlassPillButton** | Bouton pilule verre ambre | `amber_glass_pill.py` |
| **AmberGlassIconButton** | Bouton icône verre ambre | `amber_glass_pill.py` |
| **ModeSwitch** | Interrupteur Simple/Expert | `controls.py` |
| **ToggleSwitch** | Interrupteur On/Off | `controls.py` |
| **ConnectionStatusBar** | Barre de connexion WiFi/Bluetooth/USB | `connection_status_bar.py` |
| **SurfaceModeBar** | Barre modes surface (Chat/Monitor/Operate/Compose) | `surface_mode_bar.py` |

---

## 📋 RÉCAPITULATIF DES MENUS

| Menu | Fichier | Lignes | Widgets clés |
|------|---------|--------|--------------|
| **Novice Home** | `novice_home.py` | 410 | ChatBubble, MediaBar, InsightRail |
| **Expert Shell** | `expert_shell.py` | 308 | ShellHeader, NavTwoTier, SurfaceStack |
| **Shell Chrome** | `shell_chrome.py` | 280 | ShellHeader, AgentRail, ModuleChipBar |
| **Controls** | `controls.py` | 411 | ModeSwitch, ToggleSwitch |
| **Media Bar** | `media_bar.py` | 333 | CameraPreview, MicLevelWidget |
| **Insight Rail** | `insight_rail.py` | ~200 | Modèles, Hardware, Uptime |
| **Global Search** | `global_search.py` | ~100 | SearchResult |
| **Health Widget** | `health_widget.py` | ~80 | MetricCard |
| **Nav Two Tier** | `nav_two_tier.py` | ~150 | Ligne 1 + Ligne 2 contextuelle |
| **Surface Views** | `surface_views.py` | ~200 | Chat/Monitor/Operate/Compose |

---

## 🌐 PRÉSENCE DES DEVICES — `ui/connection_status_bar.py`

```
┌─────────────────────────────────────────────────────────────────────┐
│ ● PC-Puissance  ○ Mini-PC  ○ Tablette  ○ iPhone  📶 WiFi  🔋 USB │
└─────────────────────────────────────────────────────────────────────┘
```

### Légende

| Device | Icône | IP | Rôle | Statut |
|--------|----|----|------|--------|
| **PC-Puissance** | 🖥️ | 10.0.0.1 | Compute + Interface | ● En ligne |
| **Mini-PC** | 💻 | 10.0.0.2 | IA Centrale (Gaia-OS + Qdrant + RAG) | ○ Hors ligne |
| **Tablette** | 📱 | 10.0.0.10 | Calendrier/Météo/Nouvelles | ○ Hors ligne |
| **iPhone** | 📱 | 10.0.0.11 | Accès distant IA | ○ Hors ligne |

### Statuts

| Symbole | Signification |
|---------|---------------|
| **●** | En ligne (connecté) |
| **○** | Hors ligne (non détecté) |
| **◐** | En cours de connexion |

---

## 🎯 POINTS D'ATTENTION

| Point | Détail |
|-------|--------|
| **Lazy-load** | Les 32 panneaux sont chargés à la demande (pas au démarrage) |
| **Thèmes** | 9 thèmes commutables à chaud (sans redémarrage) |
| **Skins** | 5 layouts commutables (même thèmes, disposition différente) |
| **Auth=0** | Toute action sortante demande confirmation |
| **Offline** | Tout fonctionne sans internet |
| **Responsive** | Layout adaptatif (mode compact prévu) |

---

*Documentation générée le 07 septembre 2026 — Gaia-Opal v1.0_Final*
*Dernière mise à jour : 07 septembre 2026*