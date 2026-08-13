# Feuille de route — Interface friendly · Mode Novice / Expert

**Version cible :** `v1.2.0-opal`  
**Dernière MAJ :** 2026-08-06  
**Statut global :** 🟢 **Livré** (mode simple + expert + PDF ergonomie/tuto)  
**Livraison :** 2026-08-06 · tag terrain en attente  
**Source de vérité produit :** [`FEUILLE-DE-ROUTE.md`](../FEUILLE-DE-ROUTE.md) · [`ETAT-PROJET.md`](../ETAT-PROJET.md)

---

## 0. Synthèse des temps prévus

| Jalon | Phase | Durée | Début | Fin | Charge estimée |
|-------|-------|-------|-------|-----|----------------|
| **U1** | Fondations mode | **3 j** | 06/08 | 08/08 | 16 h |
| **U2** | Cube chat novice | **5 j** | 09/08 | 13/08 | 32 h |
| **U3** | Caméra / micro | **4 j** | 14/08 | 19/08 | 24 h |
| **U4** | Actions NL chat | **5 j** | 20/08 | 26/08 | 30 h |
| **U5** | Autopilot Cube | **3 j** | 27/08 | 29/08 | 16 h |
| **U6** | Mode expert | **4 j** | 30/08 | 04/09 | 22 h |
| **U7** | Tests & doc | **3 j** | 05/09 | 09/09 | 18 h |
| | **TOTAL** | **27 j** | 06/08 | **09/09** | **~158 h** |

> Hypothèse : **1 développeur à temps plein** (~6 h productives/jour). Week-ends non comptés.  
> Marge recommandée : **+20 %** (imprévus matériel caméra, tests Windows) → livraison sécurisée **~16/09**.

### Calendrier visuel (semaines)

| Semaine | Dates | Jalons | Livrable intermédiaire |
|---------|-------|--------|------------------------|
| **S1** | 06–10 août | U1 + U2 (début) | Bascule novice/expert · début chat |
| **S2** | 11–17 août | U2 (fin) + U3 | Chat type ChatGPT · caméra/micro |
| **S3** | 18–24 août | U4 + U5 (début) | Actions NL · Autopilot depuis Cube |
| **S4** | 25–31 août | U5 (fin) + U6 | Sidebar expert · 5 groupes |
| **S5** | 01–09 sept. | U7 | Tests · doc · tag `v1.2.0-opal` |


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
| Interface mode simple | `ui/novice_home.py` | ✅ Fait | Chat + ambiances + accès rapide |
| Réponses friendly | `core/friendly_reply.py` | ✅ Fait | Branché au chat novice |
| Barre caméra / micro | `ui/media_bar.py` | ✅ Fait | Intégré NoviceHome |
| Ambiances compagnon | `core/companion_vibes.py` | ✅ Fait | 11 profils + suggestions |
| Ergonomie modules | `core/module_ergonomics.py` | ✅ Fait | Matrice + `nav_groups_simple()` |
| Vue simple panneaux | `apps/base.py` | ✅ Fait | `GAIA_SIMPLE_UI=1` défaut |
| Intents NL 21 modules | `core/nl_intents.py` | ✅ Fait | Routeur existant |
| Chat Ga-ia | `gaia_chat.py` | ✅ Fait | Mode expert technique |
| Shell principal | `gaia_opal.py` | ✅ Fait | Bascule novice/expert |
| Registre apps | `apps/registry.py` | ✅ Fait | `EXPERT_NAV_GROUPS` (5 groupes) |
| PDF ergonomie | `presentation-ergonomie.html` | ✅ Fait | 15 p. · `Creer-Presentation-Ergonomie.bat` |
| PDF tuto fonctionnement | `tuto-fonctionnement.html` | ✅ Fait | 32 p. · `Creer-Tuto-Fonctionnement.bat` |
| PDF famille / entreprise | `build_audience_presentation.py` | ✅ Fait | 29 + 30 p. |
| Captures validation | `docs/validation/screenshots/` | ✅ Fait | 21 modules + index HTML |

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

| ID | Jalon | Version | Durée | Fin prévue | Critère de fin visible |
|----|-------|---------|-------|------------|------------------------|
| **U1** | Fondations mode | v1.2.0 | 3 j | **08/08** | `ui_mode` persisté · bascule novice ↔ expert sans redémarrage |
| **U2** | Cube chat novice | v1.2.0 | 5 j | **13/08** | Interface type ChatGPT · bulles Réflexion + Réponse · aucun code affiché |
| **U3** | Média intégré | v1.2.0 | 4 j | **19/08** | Caméra live · micro avec niveau · masquer / mute / switch |
| **U4** | Actions depuis le chat | v1.2.0 | 5 j | **26/08** | Image, 3D, code, agenda, mail, réseau via phrases NL |
| **U5** | Autopilot depuis Cube | v1.2.0 | 3 j | **29/08** | Toggle ON/OFF + objectifs en langage courant |
| **U6** | Mode expert réorganisé | v1.2.0 | 4 j | **04/09** | 5 groupes sidebar · Cube masqué · navigation claire |
| **U7** | Qualité & doc | v1.2.0 | 3 j | **09/09** | Tests GUI · tutoriel PDF novice · README à jour |

---

## 5. Feuille de route détaillée par phase

### Phase 0 — Fondations (U1) · Priorité P0 · **3 j · 06/08 → 08/08**

| ID | Tâche | Durée | Fin | Fichiers | Livrable | Statut |
|----|-------|-------|-----|----------|----------|--------|
| U1.1 | Ajouter `ui_mode` aux DEFAULTS | 2 h | 06/08 | `core/gaia_common.py` | Clé `novice` par défaut | ⏳ |
| U1.2 | API get/set mode | — | ✅ | `core/ui_mode.py` | Déjà créé | ✅ |
| U1.3 | Filtrer apps par mode | 4 h | 06/08 | `apps/registry.py` | `list_apps_for_mode()`, groupes expert | ⏳ |
| U1.4 | Reconstruire sidebar selon mode | 1 j | 07/08 | `gaia_opal.py` | Novice : sidebar cachée · Expert : groupes | ⏳ |
| U1.5 | Persister bascule | 2 h | 07/08 | `gaia_opal.py` + `set_cfg` | Redémarrage conserve le mode | ⏳ |
| U1.6 | Tests unitaires mode | 3 h | 08/08 | `tests/test_ui_mode.py` | get/set/invalid mode | ⏳ |

**Critère U1 :** Lancer Gaia-Opal → mode novice par défaut → un switch bascule en expert → sidebar réapparaît groupée → relancer l'app → mode conservé.

---

### Phase 1 — Interface Cube novice (U2) · Priorité P0 · **5 j · 09/08 → 13/08**

| ID | Tâche | Durée | Fin | Fichiers | Livrable | Statut |
|----|-------|-------|-----|----------|----------|--------|
| U2.1 | Nouveau panneau chat plein écran | 1 j | 09/08 | `ui/novice_home.py` | Layout ChatGPT : header, scroll, input | ⏳ |
| U2.2 | Bulles Réflexion / Réponse / Action | 1 j | 10/08 | `ui/novice_home.py` | 3 types visuels distincts | ⏳ |
| U2.3 | Brancher `GaiaAgent` + NL intents | 1 j | 11/08 | `gaia_chat.py`, `core/nl_intents.py` | Pipeline novice sans JSON | ⏳ |
| U2.4 | Formater réponses friendly | 4 h | 11/08 | `core/friendly_reply.py` | Module prêt · brancher | 🟡 |
| U2.5 | Remplacer `CubeHome` | 4 h | 12/08 | `ui_cube.py` | Cube = chat novice | ⏳ |
| U2.6 | Message d'accueil simple | 3 h | 12/08 | `ui/novice_home.py` | FR courant, exemples cliquables | ⏳ |
| U2.7 | Masquer colonne droite en novice | 3 h | 13/08 | `gaia_opal.py` | StatusColumn réduite ou cachée | ⏳ |

**Exemples de phrases novice (à supporter dès U2) :**

- *« Bonjour, que peux-tu faire ? »*
- *« Montre-moi mon agenda »*
- *« Crée une image d'un chat sur la lune »*
- *« Génère un objet 3D : une tasse »*
- *« Écris un petit script Python pour renommer des fichiers »*

**Critère U2 :** Utilisateur novice ouvre Gaia → une seule interface chat → pose une question → voit d'abord une bulle « Réflexion » puis une réponse en français simple, sans `fichier.py` ni JSON.

---

### Phase 2 — Caméra, micro, média (U3) · Priorité P1 · **4 j · 14/08 → 19/08**

| ID | Tâche | Durée | Fin | Fichiers | Livrable | Statut |
|----|-------|-------|-----|----------|----------|--------|
| U3.1 | Widget aperçu caméra | — | ✅ | `ui/media_bar.py` | `CameraPreview` | ✅ |
| U3.2 | Widget niveau micro | — | ✅ | `ui/media_bar.py` | `MicLevelWidget` | ✅ |
| U3.3 | Intégrer MediaBar au Cube | 1 j | 15/08 | `ui/novice_home.py` | Panneau droit ou bas repliable | ⏳ |
| U3.4 | Boutons masquer / mute | 4 h | 15/08 | `ui/media_bar.py` | Tests UI Windows | 🟡 |
| U3.5 | Switch vue caméra ↔ micro | 2 h | 16/08 | `ui/media_bar.py` | `btn_switch` | 🟡 |
| U3.6 | NL : activer caméra / micro | 1 j | 17/08 | `core/nl_intents.py` | Intents + actions MediaBar | ⏳ |
| U3.7 | Liste périphériques friendly | 4 h | 18/08 | `modules/devices.py` | Noms lisibles dans combos | ⏳ |
| U3.8 | Arrêt propre à la fermeture | 2 h | 19/08 | `gaia_opal.py` | `media_bar.stop_all()` | ⏳ |

**Critère U3 :** Depuis le chat novice : clic « Activer la caméra » → flux vidéo visible · clic « Micro » → barres de niveau · « Masquer » cache le panneau · demande *« montre la caméra »* active le flux.

---

### Phase 3 — Actions intelligentes depuis le chat (U4) · Priorité P1 · **5 j · 20/08 → 26/08**

| ID | Tâche | Durée | Fin | Action utilisateur | Backend | Statut |
|----|-------|-------|-----|-------------------|---------|--------|
| U4.1 | Image / illustration | 4 h | 20/08 | *« Dessine… »* | `dreams` → `illustrate` | ✅ intent |
| U4.2 | Objet 3D | 4 h | 20/08 | *« Crée un STL… »* | `studio3d` → `generate` | ✅ intent |
| U4.3 | Code friendly | 1 j | 21/08 | *« Écris un script… »* | Ollama + skill | ⏳ |
| U4.4 | Agenda | 4 h | 22/08 | *« Ajoute un rappel… »* | `daily_agent` | ✅ intent |
| U4.5 | Courriel brouillon | 1 j | 23/08 | *« Prépare un mail… »* | `email_client.draft` | ⏳ |
| U4.6 | Réseau lecture | 3 h | 23/08 | *« Scan wifi »* | `wifi_scan` | ✅ intent |
| U4.7 | Domotique + confirmation | 1 j | 25/08 | *« Allume la lumière »* | `domotic` | ⏳ |
| U4.8 | Bulles « Action en cours » | 4 h | 26/08 | Feedback visuel | Pendant appel outil | ⏳ |

**Règle Trust novice :** Les actions mutatives affichent une **explication simple** + bouton *« Confirmer »* dans le chat (pas de jeton technique visible).

| Action | Novice | Message type |
|--------|--------|--------------|
| Envoyer un mail | Confirmation | *« Je suis prêt à envoyer ce message. Confirmez-vous ? »* |
| Déployer | Bloqué direct | *« Le déploiement passe par le mode autonome. Voulez-vous activer Autopilot ? »* |
| Wi-Fi connecter | Confirmation | *« Je vais me connecter à [réseau]. C'est bon pour vous ? »* |

**Critère U4 :** 8 scénarios ci-dessus testables en langage courant depuis le Cube, avec retours lisibles.

---

### Phase 4 — Autopilot depuis le Cube (U5) · Priorité P1 · **3 j · 27/08 → 29/08**

| ID | Tâche | Durée | Fin | Fichiers | Livrable | Statut |
|----|-------|-------|-----|----------|----------|--------|
| U5.1 | Toggle Autopilot header | 4 h | 27/08 | `ui/novice_home.py` | Switch ON/OFF visible | ⏳ |
| U5.2 | NL activer / désactiver | — | ✅ | `core/nl_intents.py` | intents autopilot_on/off | ✅ |
| U5.3 | Champ objectif intégré | 1 j | 28/08 | `ui/novice_home.py` | *« Fais ceci pour moi : … »* | ⏳ |
| U5.4 | Statut file friendly | 4 h | 28/08 | `core/autopilot.py` | *« 2 tâches en attente »* | ⏳ |
| U5.5 | Kill-switch accessible | 3 h | 29/08 | `ui/novice_home.py` | Bouton urgence rouge | ⏳ |
| U5.6 | Badge sidebar expert | — | ✅ | `gaia_opal.py` | Pulse Autopilot | ✅ |

**Critère U5 :** Novice active Autopilot depuis le chat → pose un objectif en français → voit la progression en langage simple → peut tout arrêter d'un clic.

---

### Phase 5 — Mode expert réorganisé (U6) · Priorité P2 · **4 j · 30/08 → 04/09**

**Regroupement sidebar (5 domaines, 20 apps — Cube masqué)**

| Groupe | Icône | Modules |
|--------|-------|---------|
| **Parler & Créer** | 💬 | Chat, Rêves, 3D, Voix |
| **Quotidien** | 📅 | Agenda, Courriel, Fichiers, Réseau |
| **Environnement** | 🏠 | Maison, Sense, World, Vision |
| **Agent & Ops** | 🚀 | Autopilot, Skills, Fleet, Deploy |
| **Technique** | 🔧 | Terminal, Code Graph, Santé, GitHub |

| ID | Tâche | Durée | Fin | Fichiers | Livrable | Statut |
|----|-------|-------|-----|----------|----------|--------|
| U6.1 | Constante `EXPERT_NAV_GROUPS` | 4 h | 30/08 | `apps/registry.py` | Groupes + ordre | ⏳ |
| U6.2 | Sidebar en-têtes section | 1 j | 31/08 | `gaia_opal.py` | QLabel séparateurs | ⏳ |
| U6.3 | Switch « Mode novice » | 4 h | 01/09 | `gaia_opal.py` | Retour au Cube | ⏳ |
| U6.4 | Masquer Cube en expert | 2 h | 01/09 | `apps/registry.py` | `cube` absent nav | ⏳ |
| U6.5 | Conserver StatusColumn | — | ✅ | `ui/status_column.py` | Visible en expert | ✅ |
| U6.6 | Lien « Interface simple » | 4 h | 02/09 | `gaia_chat.py` | Retour novice | ⏳ |

**Critère U6 :** Bascule expert → sidebar 5 sections lisibles → aucun bouton perdu → retour novice en 1 clic.

---

### Phase 6 — Qualité, tests, documentation (U7) · Priorité P2 · **3 j · 05/09 → 09/09**

| ID | Tâche | Durée | Fin | Livrable | Statut |
|----|-------|-------|-----|----------|--------|
| U7.1 | `tests/test_ui_mode.py` | 3 h | 05/09 | Tests mode | ⏳ |
| U7.2 | `tests/test_friendly_reply.py` | 3 h | 05/09 | Pas de fuite JSON/code | ⏳ |
| U7.3 | Test GUI novice | 4 h | 06/09 | Scénario Cube | ⏳ |
| U7.4 | MAJ présentation PDF | 4 h | 07/09 | Section Mode novice | ⏳ |
| U7.5 | MAJ `README.md` | 2 h | 07/09 | Capture + switch | ⏳ |
| U7.6 | Tutoriel `MODE-NOVICE.md` | 4 h | 08/09 | Guide grand public | ⏳ |
| U7.7 | `Lancer-Tests-UI-Novice.bat` | 2 h | 09/09 | Script Windows | ⏳ |
| U7.8 | Tag `v1.2.0-opal` | 2 h | 09/09 | Release + `TEST_LOG.md` | ⏳ |

---

## 6. Planning détaillé (Gantt)

```mermaid
gantt
    title Roadmap UI Novice/Expert v1.2.0 — 27 jours ouvrés
    dateFormat YYYY-MM-DD
    axisFormat %d/%m
    section U1 Fondations
    U1.1–U1.3 Config registry      :u1a, 2026-08-06, 1d
    U1.4–U1.5 Shell sidebar        :u1b, 2026-08-07, 1d
    U1.6 Tests mode                :u1c, 2026-08-08, 1d
    section U2 Cube chat
    U2.1–U2.2 Layout bulles        :u2a, 2026-08-09, 2d
    U2.3–U2.4 Agent friendly       :u2b, 2026-08-11, 1d
    U2.5–U2.7 Intégration shell     :u2c, 2026-08-12, 2d
    section U3 Média
    U3.3–U3.5 Intégration MediaBar :u3a, 2026-08-14, 2d
    U3.6–U3.8 NL devices cleanup   :u3b, 2026-08-17, 2d
    section U4 Actions NL
    U4.1–U4.2 Image 3D             :u4a, 2026-08-20, 1d
    U4.3–U4.5 Code mail agenda     :u4b, 2026-08-21, 2d
    U4.6–U4.8 Réseau domotique     :u4c, 2026-08-24, 2d
    section U5 Autopilot
    U5.1–U5.5 Toggle goals kill    :u5, 2026-08-27, 3d
    section U6 Expert
    U6.1–U6.4 Sidebar groupes      :u6a, 2026-08-30, 2d
    U6.5–U6.6 Liens retour         :u6b, 2026-09-02, 2d
    section U7 Qualité
    U7.1–U7.3 Tests                :u7a, 2026-09-05, 1d
    U7.4–U7.8 Doc release          :u7b, 2026-09-06, 3d
```

### Récapitulatif par semaine

| Semaine | Dates | Jalons | Charge | Livrable intermédiaire |
|---------|-------|--------|--------|------------------------|
| **S1** | 06–08 août | U1 | 16 h | Bascule novice/expert fonctionnelle |
| **S2** | 09–13 août | U2 | 32 h | Chat type ChatGPT opérationnel |
| **S3** | 14–19 août | U3 | 24 h | Caméra + micro intégrés |
| **S4** | 20–26 août | U4 | 30 h | 8 actions NL depuis le chat |
| **S5** | 27–29 août | U5 | 16 h | Autopilot depuis Cube |
| **S6** | 30 août – 04 sept. | U6 | 22 h | Sidebar expert 5 groupes |
| **S7** | 05–09 sept. | U7 | 18 h | Tests · doc · **tag v1.2.0-opal** |

**Total : 27 jours ouvrés · ~158 h · livraison 09/09/2026** (marge +20 % → 16/09)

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

## 11. Suivi d'avancement (à mettre à jour chaque vendredi)

| Phase | Progression | Début | Fin prévue | Charge | Écart |
|-------|-------------|-------|------------|--------|-------|
| U1 Fondations | █░░░░░░░░░ 10% | 06/08 | **08/08** | 16 h | — |
| U2 Cube chat | ░░░░░░░░░░ 0% | 09/08 | **13/08** | 32 h | — |
| U3 Média | ███░░░░░░░ 30% | 14/08 | **19/08** | 24 h | — |
| U4 Actions NL | ██░░░░░░░░ 20% | 20/08 | **26/08** | 30 h | — |
| U5 Autopilot | █░░░░░░░░░ 10% | 27/08 | **29/08** | 16 h | — |
| U6 Expert | ░░░░░░░░░░ 0% | 30/08 | **04/09** | 22 h | — |
| U7 Qualité | ░░░░░░░░░░ 0% | 05/09 | **09/09** | 18 h | — |

| Indicateur | Valeur |
|------------|--------|
| **Jours consommés** | 0 / 27 |
| **Heures consommées** | ~8 h (fondations partielles) |
| **Date tag `v1.2.0-opal`** | **09/09/2026** (sécurisé : 16/09) |
| **Prochaine échéance** | **08/08** — fin U1 Fondations |

---

*Gaia-Opal — interface pour tous · novice par défaut · expert quand il le faut*
