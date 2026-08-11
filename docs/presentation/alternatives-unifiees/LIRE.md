# Gaia-Opal v5.0.0-opal — 5 interfaces unifiées

> **Comment lire ce document**
> - **Sur GitHub** (connecté) : ce fichier s'affiche directement, lisible.
> - **Sur votre PC** : double-cliquez `Lancer-Presentations-UI-Unifiee.bat` ou ouvrez `docs/presentation/alternatives-unifiees/lire.html`.
> - Les liens htmlpreview **ne fonctionnent pas** — dépôt privé.

## Contexte

Gaia-Opal propose aujourd'hui **deux interfaces** :

- **Mode simple** : chat + combo **7 agents** + tiroirs 🧠📷

- **Mode expert** : **300 modules** en 5 groupes sidebar

Objectif : **un seul mode**, 5 zones, sans bascule Simple/Expert visible.

### Les 5 zones proposées

| Zone | Rôle |
|------|------|
| ✨ **Ga-ia** | Chat, modèle, auto, savoir (tiroir 🧠) |
| 🎨 **Création** | Images, rêves, 3D, voix, vision 3D |
| 📶 **Connexion** | Wi-Fi, Mesh RJ45, iPhone, OAuth QR |
| 📅 **Quotidien** | Agenda, courriel, fichiers, plugins |
| ⚙ **Paramètres** | settings_hub V232, sync, sécurité, avancé |

Nouveautés v3 : Mesh RJ45 (V224), sync iPhone (V227), OAuth QR (V228), settings_hub (V232), audit sécurité (V235).

---

## Concept 1 — Chat d'abord

*Une fenêtre, une conversation — tout le reste en second plan*

### Principe
L'utilisateur ne choisit jamais d'agent. Ga-ia route en silence vers Création, Connexion, Quotidien ou Paramètres. Les 5 pastilles en bas servent de raccourcis directs vers les hubs.

### Navigation
- Écran unique : fil de chat + zone média contextuelle
- Barre basse : 5 pastilles (zones), jamais 7 agents
- Clic pastille → ouvre le hub sans quitter le chat
- Pas de sidebar, pas de mode expert visible

### Accès aux 300 modules
- NL : « scan wifi », « montre mon agenda » → core/nl_intents.py
- Pastille 🎨 → imagegen, dreams, studio3d, voice, vision_3d
- Paramètres › Avancé : terminal, deploy, fleet, autopilot (Trust=0)

### Fusion agents
Les 7 agents simple (README v3) fusionnent en 5 zones : Savoir→tiroir Ga-ia, Vision→Création, Système→Connexion, Ops→Paramètres›Avancé

**Avantages**
- Courbe d'apprentissage minimale
- Cohérent avec « compagnon vivant »
- Aucune charge cognitive (pas de combo agent)

**Limites**
- Utilisateurs power moins de contrôle direct
- Modules techniques peu visibles

**Idéal pour :** Famille, télétravail, usage quotidien conversationnel

---

## Concept 2 — Hubs en tuiles

*5 portes d'entrée — chaque zone déploie ses modules*

### Principe
L'accueil affiche 5 grandes tuiles égales. Un clic ouvre une sous-grille filtrée. Navigation en deux niveaux maximum : Zone → Module.

### Navigation
- Écran d'accueil : 5 tuiles pleine largeur
- Clic tuile → grille des modules de la zone
- Fil d'Ariane : Accueil › Création › Images
- Bouton « Parler à Ga-ia » flottant en bas à droite

### Accès aux 300 modules
- 300 modules répartis sous 5 zones (+ Avancé repliable)
- Tuiles icône + libellé · thème Orange Rouille homogène
- Favoris épinglables (agenda, chat, images…)

### Fusion agents
Les 5 groupes expert (Parler&Créer, Quotidien, Environnement, Ops, Technique) se replient en 5 tuiles d'accueil.

**Avantages**
- Très lisible visuellement
- Découverte naturelle des modules
- Pas de texte à taper pour naviguer

**Limites**
- Deux clics minimum pour un module profond
- Écran d'accueil peut sembler chargé avec favoris

**Idéal pour :** Tablette, écran tactile, utilisateurs visuels

---

## Concept 3 — Rail contextuel

*5 icônes à gauche — contenu et raccourcis à droite*

### Principe
Inspiré des apps modernes (mail, musique). Rail fixe de 5 zones. Le centre affiche le hub ou module actif. Recherche globale en haut.

### Navigation
- Rail gauche 52 px : 5 icônes (texture Wasteland)
- Bandeau : titre zone + recherche NL + fil d'Ariane
- Centre : module actif (GAIA_SIMPLE_UI=1 par défaut)
- Inspecteur droit repliable — comme expert v3 actuel

### Accès aux 300 modules
- Zone Connexion : network, mesh V224, mobile_sync V227, oauth_qr V228
- Recherche : accès direct aux 24 apps
- Accents cuivre par zone (ui/agent_tokens.py · Orange Rouille)

### Fusion agents
Rail = 5 zones. Proche sidebar expert v3 mais réduite à 5 entrées au lieu de 5 groupes × N modules.

**Avantages**
- Navigation rapide entre zones
- Équilibre densité / lisibilité
- Proche de l'architecture expert v3 (sidebar + centre + inspecteur)

**Limites**
- Rail peut être étroit sur petits écrans
- Inspecteur droit = complexité si toujours visible

**Idéal pour :** Desktop quotidien, utilisateurs intermédiaires

---

## Concept 4 — Onglets + recherche

*5 onglets en haut — palette universelle pour tout atteindre*

### Principe
Onglets horizontaux classiques. La recherche ⌘K est le raccourci principal pour power users. Les onglets structurent, la recherche accélère.

### Navigation
- Barre recherche persistante (haut)
- 5 onglets : Ga-ia · Création · Connexion · Quotidien · Paramètres
- Sous chaque onglet : chips modules + panneau actif
- Historique récent sous la recherche

### Accès aux 300 modules
- ⌘K : « plugins », « audit sécurité », « sync iphone » → saut direct
- Chips : modules du groupe expert correspondant
- Paramètres = settings_hub V232 (comptes, Mesh, 2FA, UI)

### Fusion agents
Onglet = zone. Routage NL (nl_intents.py) + detect_agent() en arrière-plan. Savoir via tiroir 🧠 ou recherche.

**Avantages**
- Familier (navigateur, IDE)
- Recherche compense la profondeur
- Bonne scalabilité (nouveaux modules)

**Limites**
- Onglets + chips = deux niveaux visuels
- Recherche nécessaire pour modules rares

**Idéal pour :** Power users légers, développeurs occasionnels

---

## Concept 5 — Flux unique

*Un seul défilement — sections repliables par intention*

### Principe
Fini les modes et sidebars. Une colonne centrale avec sections : Aujourd'hui, Créer, Connecter, Savoir, Avancé. Scroll = carte mentale de l'app.

### Navigation
- Colonne unique scrollable
- Sections repliables (accordéon)
- Section ouverte = grille modules + chat intégré
- En-tête fixe : logo + recherche + profil sync

### Accès aux 300 modules
- « Aujourd'hui » : agenda, mail, fichiers (80 % usage familial)
- « Avancé » replié : terminal, deploy, fleet, codegraph, unreal
- settings_hub V232 accessible depuis section Paramètres

### Fusion agents
Sections = fusion des 5 groupes expert + 7 agents. Routage 100 % interne. Compagnon vivant (11 ambiances) sur section Ga-ia.

**Avantages**
- Vue d'ensemble immédiate
- Pas de navigation latérale
- Sections repliables = épuré par défaut

**Limites**
- Scroll long si tout déplié
- Moins adapté aux workflows multi-fenêtres

**Idéal pour :** Usage familial, premier contact, démo produit

---

## Synthèse

| # | Concept | Approche | Public |
|---|---------|----------|--------|
| 1 | **Chat d'abord** | Une fenêtre, une conversation — tout le reste en second plan | Famille, télétravail, usage quotidien conversationnel |
| 2 | **Hubs en tuiles** | 5 portes d'entrée — chaque zone déploie ses modules | Tablette, écran tactile, utilisateurs visuels |
| 3 | **Rail contextuel** | 5 icônes à gauche — contenu et raccourcis à droite | Desktop quotidien, utilisateurs intermédiaires |
| 4 | **Onglets + recherche** | 5 onglets en haut — palette universelle pour tout atteindre | Power users légers, développeurs occasionnels |
| 5 | **Flux unique** | Un seul défilement — sections repliables par intention | Usage familial, premier contact, démo produit |

### Recommandation hybride

Combiner :
1. **Rail contextuel** (concept 3) — structure desktop proche expert v3
2. **Chat Ga-ia par défaut** (concept 1) — écran d'accueil conversationnel
3. **Recherche rapide** (concept 4) — accès direct aux modules

S'appuyer sur `settings_hub` V232 pour la zone Paramètres. Supprimer le toggle Simple/Expert.

---

*Gaia-Opal v5.0.0-opal · Document de conception · Eliian3009/Gaia-Supervisor*
