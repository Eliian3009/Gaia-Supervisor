# 🗺️ Roadmap Gaia-Opal — Plan de développement structuré

**Version :** 1.0  
**Date :** Septembre 2026  
**Objectif :** Plan complet d'implémentation des modules Gaia-Opal

---

## 📋 Vue d'ensemble

Gaia-Opal est une application desktop PyQt6 de contrôle IA locale. Ce roadmap détaille l'implémentation des modules manquants, organisés par phases de complexité croissante.

---

## 🏗️ Architecture technique

```
gaia_opal_v93.py
├── modules/
│   ├── camera_manager.py          # ✅ OpenCV caméras
│   ├── network_control.py         # ✅ PowerShell WiFi/BT/USB
│   ├── image_generator.py         # ✅ Diffusers FLUX/SDXL
│   ├── comfyui_client.py          # ✅ Client ComfyUI
│   ├── voice_engine.py            # 🟡 TTS + STT local
│   ├── document_rag.py            # 🟡 Qdrant + indexation
│   ├── terminal_ssh.py            # 🟡 SSH distant
│   ├── notification_push.py       # 🟡 Push iPhone/Mini-PC
│   ├── kanban_board.py            # 🟡 Gestion projets
│   └── [futurs modules...]
├── ui/
│   ├── theme_engine.py            # ✅ Thèmes
│   ├── components/                # ✅ Composants réutilisables
│   └── ...
└── ...
```

---

## 📅 Phase 1 — Fondations (Semaine 1-2)

### 1.1 Module Voix (`voice_engine.py`)

**Objectif :** Parler à Gaia-Opal, recevoir des réponses vocales.

#### Sous-tâches

| Tâche | Description | Durée |
|-------|-------------|-------|
| **TTS Local** | Synthèse vocale avec `pyttsx3` ou `edge-tts` | 2j |
| **STT Local** | Reconnaissance vocale avec `whisper.cpp` ou `vosk` | 3j |
| **Interface micro** | Bouton push-to-talk, indicateur visuel | 1j |
| **Réponse vocale** | Gaia répond avec sa voix | 1j |
| **Tests** | Validation Windows, latence | 1j |

**Livrable :** `modules/voice_engine.py` + intégration Chat

**Code exemple :**
```python
class VoiceEngine:
    def __init__(self):
        self.tts_engine = None  # pyttsx3 / edge-tts
        self.stt_engine = None  # whisper / vosk
    
    def speak(self, text: str):
        """Convertit texte → parole"""
        pass
    
    def listen(self) -> str:
        """Convertit parole → texte"""
        pass
```

---

### 1.2 Module Documents/RAG (`document_rag.py`)

**Objectif :** Rechercher dans tous les fichiers locaux avec Qdrant.

#### Sous-tâches

| Tâche | Description | Durée |
|-------|-------------|-------|
| **Scanner fichiers** | Parcours récursif, filtres extensions | 1j |
| **Indexation** | Embedding avec `sentence-transformers` | 2j |
| **Qdrant local** | Stockage vectoriel, recherche | 2j |
| **Interface recherche** | Barre de recherche, résultats | 1j |
| **Sync auto** | Surveillance modifications | 1j |
| **Tests** | Pertinence, vitesse | 1j |

**Livrable :** `modules/document_rag.py` + onglet Documents

---

## 📅 Phase 2 — Contrôle distant (Semaine 3-4)

### 2.1 Module Terminal SSH (`terminal_ssh.py`)

**Objectif :** Contrôler le Mini-PC depuis l'interface.

#### Sous-tâches

| Tâche | Description | Durée |
|-------|-------------|-------|
| **Connexion SSH** | `paramiko` ou `asyncssh` | 2j |
| **Terminal intégré** | Widget terminal xterm.js-like | 2j |
| **Gestion clefs** | SSH keys, authentification | 1j |
| **Multi-onglets** | Plusieurs sessions | 1j |
| **Scripts auto** | Commandes prédéfinies | 1j |

**Livrable :** `modules/terminal_ssh.py` + onglet Terminal

---

### 2.2 Module Notifications (`notification_push.py`)

**Objectif :** Recevoir des alertes système et les pousser vers iPhone.

#### Sous-tâches

| Tâche | Description | Durée |
|-------|-------------|-------|
| **Alertes système** | CPU élevé, disque plein, etc. | 1j |
| **Push local** | Notifications Windows | 1j |
| **Push distant** | ntfy.sh ou app iPhone | 2j |
| **Historique** | Log des notifications | 1j |
| **Filtres** | Configurer les alertes | 1j |

**Livrable :** `modules/notification_push.py`

---

## 📅 Phase 3 — Productivité (Semaine 5-6)

### 3.1 Module Kanban (`kanban_board.py`)

**Objectif :** Gérer les projets Gaia visuellement.

#### Sous-tâches

| Tâche | Description | Durée |
|-------|-------------|-------|
| **Board Kanban** | Colonnes, cartes, drag & drop | 3j |
| **Tâches IA** | Création de tâches depuis le chat | 1j |
| **Synchronisation** | Sauvegarde locale + sync | 1j |
| **Vues** | Liste, board, calendrier | 2j |

**Livrable :** `modules/kanban_board.py` + onglet Projets

---

### 3.2 Module Agenda (`agenda_module.py`)

**Objectif :** Planning, rappels, événements.

#### Sous-tâches

| Tâche | Description | Durée |
|-------|-------------|-------|
| **Calendrier** | Vue mensuelle, hebdo, quotidienne | 2j |
| **Événements** | CRUD, récurrence | 1j |
| **Rappels** | Notifications, alarmes | 1j |
| **Sync multi-devices** | CalDAV ou custom | 2j |

**Livrable :** `modules/agenda_module.py` + onglet Agenda

---

## 📅 Phase 4 — Multi-devices (Semaine 7-8)

### 4.1 Module Mesh (`mesh_controller.py`)

**Objectif :** Gérer la flotte de devices (PC, Mini-PC, Tablette, iPhone).

#### Sous-tâches

| Tâche | Description | Durée |
|-------|-------------|-------|
| **Découverte** | Scan réseau, détection auto | 2j |
| **Topologie visuelle** | Graphe réseau interactif | 2j |
| **Santé devices** | Ping, CPU, RAM par device | 1j |
| **Routage** | Gestion des flux | 2j |

**Livrable :** `modules/mesh_controller.py` + onglet Mesh

---

### 4.2 Module Sync (`sync_engine.py`)

**Objectif :** Synchroniser fichiers et données entre devices.

#### Sous-tâches

| Tâche | Description | Durée |
|-------|-------------|-------|
| **Transfert fichiers** | FTP/SMB local | 2j |
| **Conflits** | Détection, résolution | 1j |
| **Versionnement** | Historique, restauration | 1j |
| **Chiffrement** | Transferts sécurisés | 1j |

**Livrable :** `modules/sync_engine.py`

---

## 📅 Phase 5 — Avancé (Semaine 9-12)

### 5.1 Module 3D (`generator_3d.py`)

**Objectif :** Générer des modèles 3D imprimables (STL).

#### Sous-tâches

| Tâche | Description | Durée |
|-------|-------------|-------|
| **Text-to-3D** | Nemotron → spec → CadQuery | 3j |
| **Aperçu 3D** | Visualisation PyQt3D ou matplotlib | 2j |
| **Export STL** | Fichiers imprimables | 1j |

**Livrable :** `modules/generator_3d.py` + onglet 3D

---

### 5.2 Module Design (`design_ui.py`)

**Objectif :** Prototypage rapide d'interfaces.

#### Sous-tâches

| Tâche | Description | Durée |
|-------|-------------|-------|
| **Canvas** | Zone de dessin vectoriel | 3j |
| **Composants** | Boutons, inputs, layouts | 2j |
| **Export CSS/HTML** | Génération de code | 2j |

**Livrable :** `modules/design_ui.py` + onglet Design

---

## 📅 Phase 6 — Intelligence (Semaine 13-16)

### 6.1 Module Compagnon (`companion_ai.py`)

**Objectif :** Mode "Jarvis" — IA proactive et contextuelle.

#### Sous-tâches

| Tâche | Description | Durée |
|-------|-------------|-------|
| **Contexte** | Heure, météo, activités | 2j |
| **Proactivité** | Suggestions, alertes intelligentes | 3j |
| **Personnalité** | Configuration du ton, style | 1j |
| **Mémoire** | Historique, apprentissage | 2j |

**Livrable :** `modules/companion_ai.py`

---

### 6.2 Module Analytics (`analytics_engine.py`)

**Objectif :** Métriques avancées et prédictions.

#### Sous-tâches

| Tâche | Description | Durée |
|-------|-------------|-------|
| **Historique** | Stockage temporel | 2j |
| **Graphiques** | Visualisation matplotlib/pyqtgraph | 2j |
| **Prédictions** | Tendances, anomalies | 2j |

**Livrable :** `modules/analytics_engine.py`

---

## 📅 Phase 7 — Superpowers & Extensibilité (Semaine 17-20)

### 7.1 Intégration Superpowers (`superpowers_plugin.py`)

**Objectif :** Framework de skills pour agents de codage (obra/superpowers — 284k ⭐).

**Description :** Superpowers est un framework de "skills" et méthodologie de développement (TDD, subagent-driven, brainstorming) conçu pour les coding agents (Claude Code, Cursor, Codex, Gemini CLI…).

| Tâche | Description | Durée |
|-------|-------------|-------|
| Étude | Analyser les skills Superpowers réutilisables | 2j |
| Wrapper | Créer un adaptateur pour Gaia | 3j |
| Skills Gaia | Adapter les skills TDD, brainstorming, review | 5j |
| Intégration UI | Onglet "Agent de codage" dans Gaia | 3j |

**Livrable :** `modules/superpowers_plugin.py` + onglet "Superpowers"

**Dépôt :** https://github.com/obra/superpowers

**Pourquoi maintenant ?** Quand Gaia aura un mode "agent de codage" (génération de code, refactoring, debugging), Superpowers fournira la méthodologie et les skills prêts à l'emploi.

**Skills Superpowers potentiellement adaptables :**
- `writing-skills` — Créer de nouveaux skills
- `brainstorming` — Avant d'écrire du code
- `subagent-driven-development` — Division en sous-tâches
- `requesting-code-review` — Revue de code
- `systematic-debugging` — Debug méthodique
- `test-driven-development` — TDD
- `verification-before-completion` — Preuves ad-hoc

---

### 7.2 Marketplace Plugins (`plugin_system.py`)

**Objectif :** Système de plugins ouvert pour la communauté.

| Tâche | Description | Durée |
|-------|-------------|-------|
| API Plugin | Interface standard | 3j |
| Découverte | Scanner les plugins installés | 2j |
| Installation | Installer/désinstaller | 2j |
| Marketplace | Catalogue en ligne | 3j |

**Livrable :** `modules/plugin_system.py` + `plugins/` directory

---

### Phase 8 — Superpowers Avancé (Semaine 21-24)

#### 8.1 Mode Agent de Codage (`coding_agent.py`)

**Objectif :** Transformer Gaia en agent de codage autonome.

| Tâche | Description | Durée |
|-------|-------------|-------|
| Base | Exécution de code, terminal | 3j |
| Refactoring | Automatisation refactoring | 2j |
| Tests | Génération de tests auto | 2j |
| Documentation | Génération doc | 2j |

**Livrable :** `modules/coding_agent.py`

---

#### 8.2 Superpowers CLI (`superpowers_cli.py`)

**Objectif :** Interface ligne de commande pour les skills Superpowers.

| Tâche | Description | Durée |
|-------|-------------|-------|
| CLI | Wrapper commandes | 2j |
| Skills | Lancer un skill spécifique | 2j |
| Intégration | Connecter à Gaia | 2j |

**Livrable :** `modules/superpowers_cli.py`

---

## 📊 Résumé des modules

| Module | Priorité | Durée | Phase |
|--------|----------|-------|-------|
| **Voix** | P1 | 8j | 1 |
| **Documents/RAG** | P1 | 8j | 1 |
| **Terminal SSH** | P2 | 7j | 2 |
| **Notifications** | P2 | 5j | 2 |
| **Kanban** | P3 | 7j | 3 |
| **Agenda** | P3 | 6j | 3 |
| **Mesh** | P4 | 7j | 4 |
| **Sync** | P4 | 6j | 4 |
| **3D** | P5 | 6j | 5 |
| **Design** | P5 | 7j | 5 |
| **Compagnon** | P6 | 8j | 6 |
| **Analytics** | P6 | 6j | 6 |
| **Superpowers** | P7 | 13j | 7 |
| **Plugin System** | P7 | 10j | 7 |
| **Coding Agent** | P8 | 9j | 8 |
| **Superpowers CLI** | P8 | 6j | 8 |

**Total :** ~110 jours-homme

---

## 📁 Structure finale cible

```
Gaia-Supervisor/
├── gaia_opal.py                   # Point d'entrée unifié (v10+)
├── modules/
│   ├── voice_engine.py            # 🎙️ TTS + STT local
│   ├── document_rag.py            # 📄 Qdrant + recherche
│   ├── terminal_ssh.py            # 🖥️ SSH distant
│   ├── notification_push.py       # 🔔 Alertes push
│   ├── kanban_board.py            # 📋 Kanban
│   ├── agenda_module.py           # 📅 Calendrier
│   ├── mesh_controller.py         # 🗺️ Multi-devices
│   ├── sync_engine.py             # 🔄 Synchronisation
│   ├── generator_3d.py            # 📐 Text-to-STL
│   ├── design_ui.py               # 🎨 Prototypage
│   ├── companion_ai.py            # 🧠 IA proactive
│   ├── analytics_engine.py        # 📊 Métriques avancées
│   ├── superpowers_plugin.py      # ⚡ Skills obra/superpowers
│   ├── plugin_system.py           # 🧩 Marketplace plugins
│   ├── coding_agent.py            # 💻 Agent de codage
│   ├── superpowers_cli.py         # 🛠 CLI Superpowers
│   ├── camera_manager.py          # ✅ OpenCV caméras
│   ├── network_control.py         # ✅ PowerShell WiFi/BT/USB
│   ├── image_generator.py         # ✅ Diffusers FLUX/SDXL
│   └── comfyui_client.py          # ✅ Client ComfyUI
├── ui/
│   ├── theme_engine.py            # ✅ Thèmes
│   ├── components/                # ✅ Composants réutilisables
│   └── ...
└── ...
```

---

## ✅ Critères de sortie

- [ ] Tests unitaires pour chaque module (250+ total)
- [ ] Documentation FR complète
- [ ] Screenshots pour chaque module
- [ ] Roadmap HTML interactive
- [ ] Build EXE fonctionnel
- [ ] Publication GitHub (quand prêt)

---

*Roadmap Gaia-Opal v2.0 · 16 modules · 110 jours · offline-first · Trust=0*

---

## 📁 Structure finale cible

```
Gaia-Supervisor/
├── gaia_opal.py                   # Point d'entrée unifié
├── modules/
│   ├── voice_engine.py            # TTS + STT
│   ├── document_rag.py            # Qdrant + recherche
│   ├── terminal_ssh.py            # SSH distant
│   ├── notification_push.py       # Alertes push
│   ├── kanban_board.py            # Kanban
│   ├── agenda_module.py           # Calendrier
│   ├── mesh_controller.py         # Multi-devices
│   ├── sync_engine.py             # Synchronisation
│   ├── generator_3d.py            # Text-to-STL
│   ├── design_ui.py               # Prototypage
│   ├── companion_ai.py            # IA proactive
│   └── analytics_engine.py        # Métriques avancées
├── ui/
│   ├── theme_engine.py
│   ├── components/
│   │   ├── IndustrialFrame.py
│   │   ├── CRTPanel.py
│   │   ├── AnalogGauge.py
│   │   └── ...
│   └── ...
└── ...
```

---

## ✅ Critères de sortie

- [ ] Tests unitaires pour chaque module (250+ total)
- [ ] Documentation FR complète
- [ ] Screenshots pour chaque module
- [ ] Roadmap HTML interactive
- [ ] Build EXE fonctionnel
- [ ] Publication GitHub (quand prêt)

---

*Gaia-Opal Roadmap v1.0 · 12 modules · 75 jours · offline-first · Trust=0*
