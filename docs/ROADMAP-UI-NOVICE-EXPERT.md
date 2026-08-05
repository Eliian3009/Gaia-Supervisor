# Feuille de route — Interface friendly · Mode Novice / Expert

**Version cible :** `v1.2.0-opal`  
**Dernière MAJ :** 2026-08-05  
**Statut global :** 🟡 **En cours** (fondations posées, intégration UI à faire)  
**Source de vérité produit :** [`FEUILLE-DE-ROUTE.md`](../FEUILLE-DE-ROUTE.md) · [`ETAT-PROJET.md`](../ETAT-PROJET.md)

---

## 1. Vision

Rendre Gaia-Opal utilisable par **n'importe qui**, sans jargon technique :

| Public | Expérience | Accès |
|--------|------------|-------|
| **Novice** (défaut) | Une seule page type **ChatGPT / DeepSeek** : conversation, réflexions visibles, réponses en **langage courant**, pas de code | Module **Cube** uniquement |
| **Expert** | Les **21 modules** réorganisés par domaine, sidebar structurée, outils avancés visibles | Bascule « Mode expert » |

**Principes UX**

- Zéro code affiché à l'utilisateur novice
- Phrases naturelles : *« crée une image de… »*, *« allume la caméra »*, *« active l'autopilot »*
- Réponses avec **bulles Réflexion** puis **Réponse** (comme les modèles avec chain-of-thought)
- Caméra et micro **visibles et contrôlables** depuis le chat (masquer, couper le son, basculer vue)
- Trust=0 conservé : confirmations humaines pour actions sensibles, expliquées en français simple

---

## 2. État d'avancement (snapshot)

| Composant | Fichier | Statut | Note |
|-----------|---------|--------|------|
| Config mode novice/expert | `core/ui_mode.py` | ✅ Fait | `ui_mode` dans `gaia.json` |
| Réponses friendly (sans code) | `core/friendly_reply.py` | ✅ Fait | Non branché au chat |
| Barre caméra / micro | `ui/media_bar.py` | 🟡 Partiel | Widget prêt, pas intégré au Cube |
| Intents NL 21 modules | `core/nl_intents.py` | ✅ Fait | Routeur existant |
| Chat Ga-ia | `gaia_chat.py` | ✅ Fait | Style technique, pas novice |
| Cube actuel | `ui_cube.py` | ⏳ À refondre | Cube 3D + dock modules |
| Shell principal | `gaia_opal.py` | ⏳ À adapter | Pas de filtre novice/expert |
| Registre apps | `apps/registry.py` | ⏳ À adapter | Pas de groupes expert |
| Présentation PDF | `docs/presentation/` | ✅ Fait | Guide entreprise 32 p. |

**Légende :** ✅ Livré · 🟡 En cours · ⏳ Planifié · ❌ Bloqué

---

## 3. Architecture cible

```mermaid
flowchart TB
  subgraph shell [gaia_opal.py]
    MODE{ui_mode}
    MODE -->|novice| NOV[Sidebar masquée]
    MODE -->|expert| EXP[Sidebar groupée]
  end

  subgraph novice [Mode Novice — Cube seul]
    CHAT[Chat plein écran]
    THOUGHT[Bulles Réflexion]
    REPLY[Bulles Réponse]
    MEDIA[Barre Caméra / Micro]
    AUTO[Toggle Autopilot]
    SW[Switch Mode expert]
    CHAT --> THOUGHT --> REPLY
    CHAT --- MEDIA
    CHAT --- AUTO
    CHAT --- SW
  end

  subgraph expert [Mode Expert — 5 domaines]
    G1[Parler et Créer]
    G2[Quotidien]
    G3[Environnement]
    G4[Agent et Ops]
    G5[Technique]
  end

  NOV --> novice
  EXP --> expert
```

---

## 4. Jalons (milestones)

| ID | Jalon | Version | Critère de fin visible |
|----|-------|---------|------------------------|
| **U1** | Fondations mode | v1.2.0 | `ui_mode` persisté · bascule novice ↔ expert sans redémarrage |
| **U2** | Cube chat novice | v1.2.0 | Interface type ChatGPT · bulles Réflexion + Réponse · aucun code affiché |
| **U3** | Média intégré | v1.2.0 | Caméra live · micro avec niveau · masquer / mute / switch |
| **U4** | Actions depuis le chat | v1.2.0 | Image, 3D, code, agenda, mail, réseau via phrases NL |
| **U5** | Autopilot depuis Cube | v1.2.0 | Toggle ON/OFF + objectifs en langage courant |
| **U6** | Mode expert réorganisé | v1.2.0 | 5 groupes sidebar · Cube masqué · navigation claire |
| **U7** | Qualité & doc | v1.2.0 | Tests GUI · tutoriel PDF novice · README à jour |

---

## 5. Feuille de route détaillée par phase

### Phase 0 — Fondations (U1) · Priorité P0

| ID | Tâche | Fichiers | Livrable | Statut |
|----|-------|----------|----------|--------|
| U1.1 | Ajouter `ui_mode` aux DEFAULTS | `core/gaia_common.py` | Clé `novice` par défaut | ⏳ |
| U1.2 | API get/set mode | `core/ui_mode.py` | ✅ Déjà créé | ✅ |
| U1.3 | Filtrer apps par mode | `apps/registry.py` | `list_apps_for_mode()`, groupes expert | ⏳ |
| U1.4 | Reconstruire sidebar selon mode | `gaia_opal.py` | Novice : sidebar cachée · Expert : groupes | ⏳ |
| U1.5 | Persister bascule | `gaia_opal.py` + `set_cfg` | Redémarrage conserve le mode | ⏳ |
| U1.6 | Tests unitaires mode | `tests/test_ui_mode.py` | get/set/invalid mode | ⏳ |

**Critère U1 :** Lancer Gaia-Opal → mode novice par défaut → un switch bascule en expert → sidebar réapparaît groupée → relancer l'app → mode conservé.

---

### Phase 1 — Interface Cube novice (U2) · Priorité P0

| ID | Tâche | Fichiers | Livrable | Statut |
|----|-------|----------|----------|--------|
| U2.1 | Nouveau panneau chat plein écran | `ui/novice_home.py` (nouveau) | Layout ChatGPT : header, scroll, input | ⏳ |
| U2.2 | Bulles Réflexion / Réponse / Action | `ui/novice_home.py` | 3 types visuels distincts | ⏳ |
| U2.3 | Brancher `GaiaAgent` + NL intents | `gaia_chat.py`, `core/nl_intents.py` | Pipeline novice sans JSON | ⏳ |
| U2.4 | Formater réponses friendly | `core/friendly_reply.py` | ✅ Module prêt · brancher | 🟡 |
| U2.5 | Remplacer `CubeHome` | `ui_cube.py` | Cube = chat novice (cube 3D optionnel fond) | ⏳ |
| U2.6 | Message d'accueil simple | `ui/novice_home.py` | FR courant, exemples cliquables | ⏳ |
| U2.7 | Masquer colonne droite en novice | `gaia_opal.py` | StatusColumn réduite ou cachée | ⏳ |

**Exemples de phrases novice (à supporter dès U2) :**

- *« Bonjour, que peux-tu faire ? »*
- *« Montre-moi mon agenda »*
- *« Crée une image d'un chat sur la lune »*
- *« Génère un objet 3D : une tasse »*
- *« Écris un petit script Python pour renommer des fichiers »*

**Critère U2 :** Utilisateur novice ouvre Gaia → une seule interface chat → pose une question → voit d'abord une bulle « Réflexion » puis une réponse en français simple, sans `fichier.py` ni JSON.

---

### Phase 2 — Caméra, micro, média (U3) · Priorité P1

| ID | Tâche | Fichiers | Livrable | Statut |
|----|-------|----------|----------|--------|
| U3.1 | Widget aperçu caméra | `ui/media_bar.py` | ✅ `CameraPreview` | ✅ |
| U3.2 | Widget niveau micro | `ui/media_bar.py` | ✅ `MicLevelWidget` | ✅ |
| U3.3 | Intégrer MediaBar au Cube | `ui/novice_home.py` | Panneau droit ou bas repliable | ⏳ |
| U3.4 | Boutons masquer caméra / mute micro | `ui/media_bar.py` | ✅ Présents · tests UI | 🟡 |
| U3.5 | Switch vue caméra ↔ micro | `ui/media_bar.py` | ✅ `btn_switch` | 🟡 |
| U3.6 | NL : activer caméra / micro | `core/nl_intents.py` | Intents + actions MediaBar | ⏳ |
| U3.7 | Liste périphériques friendly | `modules/devices.py` | Noms lisibles dans combos | ⏳ |
| U3.8 | Arrêt propre à la fermeture | `gaia_opal.py` | `media_bar.stop_all()` | ⏳ |

**Critère U3 :** Depuis le chat novice : clic « Activer la caméra » → flux vidéo visible · clic « Micro » → barres de niveau · « Masquer » cache le panneau · demande *« montre la caméra »* active le flux.

---

### Phase 3 — Actions intelligentes depuis le chat (U4) · Priorité P1

| ID | Tâche | Action utilisateur | Backend | Statut |
|----|-------|-------------------|---------|--------|
| U4.1 | Image / illustration | *« Dessine… »* | `dreams` → `illustrate` | ✅ intent existant |
| U4.2 | Objet 3D | *« Crée un STL… »* | `studio3d` → `generate` | ✅ intent existant |
| U4.3 | Code | *« Écris un script… »* | Ollama + skill optionnelle | ⏳ wrapper friendly |
| U4.4 | Agenda | *« Ajoute un rappel… »* | `daily_agent` | ✅ intent existant |
| U4.5 | Courriel brouillon | *« Prépare un mail… »* | `email_client.draft` | ⏳ message guidé |
| U4.6 | Réseau lecture | *« Scan wifi »* | `wifi_scan` | ✅ intent existant |
| U4.7 | Domotique | *« Allume la lumière salon »* | `domotic` via confirmation | ⏳ |
| U4.8 | Bulles « Action en cours » | Feedback visuel | Pendant appel outil | ⏳ |

**Règle Trust novice :** Les actions mutatives affichent une **explication simple** + bouton *« Confirmer »* dans le chat (pas de jeton technique visible).

| Action | Novice | Message type |
|--------|--------|--------------|
| Envoyer un mail | Confirmation | *« Je suis prêt à envoyer ce message. Confirmez-vous ? »* |
| Déployer | Bloqué direct | *« Le déploiement passe par le mode autonome. Voulez-vous activer Autopilot ? »* |
| Wi-Fi connecter | Confirmation | *« Je vais me connecter à [réseau]. C'est bon pour vous ? »* |

**Critère U4 :** 8 scénarios ci-dessus testables en langage courant depuis le Cube, avec retours lisibles.

---

### Phase 4 — Autopilot depuis le Cube (U5) · Priorité P1

| ID | Tâche | Fichiers | Livrable | Statut |
|----|-------|----------|----------|--------|
| U5.1 | Toggle Autopilot dans header Cube | `ui/novice_home.py` | Switch ON/OFF visible | ⏳ |
| U5.2 | NL : activer / désactiver | `core/nl_intents.py` | ✅ intents autopilot_on/off | ✅ |
| U5.3 | Champ objectif intégré | `ui/novice_home.py` | *« Fais ceci pour moi : … »* | ⏳ |
| U5.4 | Statut file d'attente friendly | `core/autopilot.py` | *« 2 tâches en attente »* | ⏳ |
| U5.5 | Kill-switch accessible | `ui/novice_home.py` | Bouton urgence rouge | ⏳ |
| U5.6 | Badge sidebar (expert) | `gaia_opal.py` | Conserver pulse Autopilot | ✅ existant |

**Critère U5 :** Novice active Autopilot depuis le chat → pose un objectif en français → voit la progression en langage simple → peut tout arrêter d'un clic.

---

### Phase 5 — Mode expert réorganisé (U6) · Priorité P2

**Regroupement sidebar (5 domaines, 20 apps — Cube masqué)**

| Groupe | Icône | Modules |
|--------|-------|---------|
| **Parler & Créer** | 💬 | Chat, Rêves, 3D, Voix |
| **Quotidien** | 📅 | Agenda, Courriel, Fichiers, Réseau |
| **Environnement** | 🏠 | Maison, Sense, World, Vision |
| **Agent & Ops** | 🚀 | Autopilot, Skills, Fleet, Deploy |
| **Technique** | 🔧 | Terminal, Code Graph, Santé, GitHub |

| ID | Tâche | Fichiers | Livrable | Statut |
|----|-------|----------|----------|--------|
| U6.1 | Constante `EXPERT_NAV_GROUPS` | `apps/registry.py` | Groupes + ordre | ⏳ |
| U6.2 | Sidebar avec en-têtes de section | `gaia_opal.py` | QLabel séparateurs | ⏳ |
| U6.3 | Switch « Mode novice » dans header | `gaia_opal.py` ou expert panel | Retour au Cube | ⏳ |
| U6.4 | Masquer Cube en expert | `apps/registry.py` | `cube` absent de nav expert | ⏳ |
| U6.5 | Conserver StatusColumn | `ui/status_column.py` | Visible en expert | ✅ |
| U6.6 | Raccourci Cube depuis Chat expert | `gaia_chat.py` | Lien *« Interface simple »* | ⏳ |

**Critère U6 :** Bascule expert → sidebar 5 sections lisibles → aucun bouton perdu → retour novice en 1 clic.

---

### Phase 6 — Qualité, tests, documentation (U7) · Priorité P2

| ID | Tâche | Livrable | Statut |
|----|-------|----------|--------|
| U7.1 | `tests/test_ui_mode.py` | Tests mode | ⏳ |
| U7.2 | `tests/test_friendly_reply.py` | Pas de fuite JSON/code | ⏳ |
| U7.3 | Test GUI novice | `test_apps_smoke` scénario Cube | ⏳ |
| U7.4 | MAJ présentation PDF | Section « Mode novice » | ⏳ |
| U7.5 | MAJ `README.md` | Capture + mode switch | ⏳ |
| U7.6 | Tutoriel `docs/tuto/MODE-NOVICE.md` | Guide grand public | ⏳ |
| U7.7 | `Lancer-Tests-UI-Novice.bat` | Script Windows | ⏳ |

---

## 6. Planning indicatif

```mermaid
gantt
    title Roadmap UI Novice/Expert v1.2.0
    dateFormat YYYY-MM-DD
    section Phase 0
    U1 Fondations mode           :u1, 2026-08-06, 3d
    section Phase 1
    U2 Cube chat novice          :u2, after u1, 5d
    section Phase 2
    U3 Caméra micro              :u3, after u2, 4d
    section Phase 3
    U4 Actions NL                :u4, after u3, 5d
    section Phase 4
    U5 Autopilot Cube            :u5, after u4, 3d
    section Phase 5
    U6 Mode expert               :u6, after u5, 4d
    section Phase 6
    U7 Tests doc                 :u7, after u6, 3d
```

| Semaine | Objectif | Jalon |
|---------|----------|-------|
| S1 | Fondations + début Cube chat | U1, U2 partiel |
| S2 | Cube complet + média | U2, U3 |
| S3 | Actions NL + Autopilot | U4, U5 |
| S4 | Expert + qualité + tag v1.2.0 | U6, U7 |

---

## 7. Dépendances techniques

| Dépendance | Impact | Mitigation |
|------------|--------|------------|
| OpenCV / caméra Windows | Crash DShow possible | Subprocess isolé (`devices.py`) · déjà en place |
| Ollama local | Chat sans LLM = mots-clés seuls | Message clair *« Installez Ollama »* |
| PyQt6 perf scroll chat | Longues conversations | Limite bulles affichées · virtualisation |
| Trust=0 + novice | Risque confusion confirmations | Bulles confirmation dédiées |
| sounddevice micro | Niveau audio VM | Fallback indicateur statique |

---

## 8. Fichiers à créer / modifier (checklist dev)

### Nouveaux fichiers

- [ ] `ui/novice_home.py` — Panneau Cube chat novice
- [ ] `tests/test_ui_mode.py`
- [ ] `tests/test_friendly_reply.py`
- [ ] `docs/tuto/MODE-NOVICE.md`
- [ ] `Lancer-Tests-UI-Novice.bat`

### Fichiers existants à modifier

- [x] `core/ui_mode.py`
- [x] `core/friendly_reply.py`
- [x] `ui/media_bar.py` (corriger indentation + intégration)
- [ ] `core/gaia_common.py` — `ui_mode` dans DEFAULTS
- [ ] `apps/registry.py` — groupes expert + filtre mode
- [ ] `ui_cube.py` — déléguer à `NoviceHome`
- [ ] `gaia_opal.py` — sidebar dynamique, switch mode
- [ ] `gaia_chat.py` — `process_novice()` optionnel
- [ ] `FEUILLE-DE-ROUTE.md` — lien jalon v1.2 UI
- [ ] `README.md` — section mode novice

---

## 9. Definition of Done — v1.2.0 UI

| Gate | Commande / preuve | Seuil |
|------|-------------------|-------|
| Mode persisté | `gaia.json` contient `ui_mode` | novice + expert testés |
| Novice seul | Lancement → 1 écran chat | 0 module visible sidebar |
| Friendly | 10 phrases test → 0 JSON/code affiché | manuel + test auto |
| Média | Caméra + micro sur PC réel | 1 flux OK |
| NL actions | 8 scénarios U4 | tous PASS |
| Autopilot | ON/OFF + 1 goal depuis chat | audit log OK |
| Expert | 5 groupes · 20 apps | navigation < 3 clics |
| Régression | `Lancer-Tests-GUI.bat` | 21 panneaux expert PASS |
| Doc | PDF + README + ce fichier | à jour |

---

## 10. Documents liés

| Document | Contenu |
|----------|---------|
| [`FEUILLE-DE-ROUTE.md`](../FEUILLE-DE-ROUTE.md) | Roadmap produit globale |
| [`docs/presentation/interfaces.html`](presentation/interfaces.html) | Guide interfaces actuel |
| [`docs/TRUST-AND-SECURITY.md`](TRUST-AND-SECURITY.md) | Trust=0 en mode novice |
| [`core/nl_intents.py`](../core/nl_intents.py) | Routeur langage courant |
| [`docs/presentation/trust_by_module.json`](presentation/trust_by_module.json) | Trust par module |

---

## 11. Suivi d'avancement (à mettre à jour)

| Phase | Progression | Date cible | Responsable |
|-------|-------------|------------|-------------|
| U1 Fondations | ░░░░░░░░░░ 10% | 2026-08-09 | — |
| U2 Cube chat | ░░░░░░░░░░ 0% | 2026-08-14 | — |
| U3 Média | ███░░░░░░░ 30% | 2026-08-18 | — |
| U4 Actions NL | ██░░░░░░░░ 20% | 2026-08-23 | — |
| U5 Autopilot | █░░░░░░░░░ 10% | 2026-08-26 | — |
| U6 Expert | ░░░░░░░░░░ 0% | 2026-08-30 | — |
| U7 Qualité | ░░░░░░░░░░ 0% | 2026-09-02 | — |

**Tag visé :** `v1.2.0-opal` après gates section 9.

---

*Gaia-Opal — interface pour tous · novice par défaut · expert quand il le faut*
