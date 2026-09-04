# Gaia — cartographie réelle des onglets et outils

Ce document décrit l’interface actuellement reliée au backend Tauri/Rust. Il est basé sur les composants et les appels présents dans `desktop/src`, pas sur les documents de présentation.

## Couche commune

### Barre de commande universelle

La barre supérieure accepte les commandes de navigation suivantes : `/hub`, `/chat`, `/notes`, `/contacts`, `/agenda`, `/fichiers`, `/savoir`, `/system`, `/sante`, `/reseau`, `/connexion`, `/images`, `/skills`, `/integrations` et `/ops`. Les variantes accentuées `santé` et `réseau`, ainsi que `connection`, sont reconnues. `/new` ouvre une nouvelle conversation locale.

### Rails et sécurité

- Le rail gauche change selon le module et porte les sous-vues, recherches et actions principales.
- Le rail droit affiche les fournisseurs, l’état des secrets et le journal d’audit.
- Les actions sensibles utilisent le modèle Trust=0 : aperçu, demande de jeton, confirmation explicite, puis exécution.
- Les secrets ne sont jamais affichés dans l’interface ni dans l’audit.
- Les états indisponibles doivent rester explicites ; aucune donnée matérielle ou réseau ne doit être inventée.

## 01 — Hub / poste de commande

Le Hub est l’écran d’accueil et le tableau de bord global. Il regroupe la navigation primaire, la télémétrie locale et les indicateurs de sécurité.

Outils et données :

- Navigation vers les dix commandes principales : Hub, Chat, Notes, Contacts, Agenda, Fichiers, Savoir, Système, Santé et Réseau.
- Accès direct aux modules complémentaires : Images, Skills, Intégrations et Ops.
- Création d’un nouveau chat Trust=0.
- Horloge locale UTC mise à jour chaque seconde.
- Télémétrie locale CPU, activité réseau, température et ventilation via `getLocalTelemetry()`.
- Affichage de la source réelle : télémétrie Rust ou mode simulé de repli.
- Jauges analogiques CPU, réseau, température et ventilateur.
- Bandeau d’instruments : horloge, signal local, voyants alimentation/Trust/local/audit et cadran d’alerte.
- Résumé du fournisseur local et des modules enregistrés.

## 02 — Chat / dialogue IA

Le Chat gère les conversations persistantes et l’envoi vers un fournisseur local ou distant.

Outils :

- `createConversation()` : crée une conversation avec titre, fournisseur et modèle.
- `listConversations()` / `getConversation()` : recharge les conversations persistées.
- `listMessages()` : recharge l’historique d’un dialogue.
- Sélection d’une conversation dans le rail gauche.
- `updateConversationProviderAndModel()` : change le fournisseur et le modèle.
- `sendChatMessage()` : envoie un message ; le flux de réponse arrive par `listenChatStream()`.
- `cancelChatStream()` : annule une réponse en cours.
- `deleteConversation()` : supprime une conversation locale.
- `requestConfirmationDraft()` puis `confirmDraft()` : flux Trust=0 pour un fournisseur distant.
- Gestion des identifiants via le coffre système : `setProviderCredential()` et `deleteProviderCredential()`.
- `listProvidersStatus()` : état des fournisseurs, clé présente ou non, et nécessité de confirmation.

Configuration locale actuelle : Ollama et modèle Qwen local configuré dans `desktop/src/config/models.ts` ; le point d’accès réseau effectif est piloté par la configuration runtime.

## 03 — Notes

Bloc-notes local SQLite avec recherche et archivage réversible.

Outils :

- `createNote()` : crée une note avec titre, contenu et tags.
- `getNote()` : charge une note sélectionnée.
- `updateNote()` : sauvegarde les modifications.
- `archiveNote()` / `unarchiveNote()` : archive ou restaure sans suppression définitive.
- `listNotes()` : liste les notes actives ou archivées.
- `searchNotes()` : recherche locale dans les notes.
- Recherche textuelle et filtre « afficher les archives ».
- Inspecteur droit : identifiant, dates, tags, statut et rappel de confidentialité.

## 04 — Contacts

Carnet d’adresses local isolé.

Outils :

- `createContact()` : crée un contact.
- `getContact()` : charge le contact sélectionné.
- `updateContact()` : sauvegarde nom, email, téléphone, société, notes et tags.
- `archiveContact()` / `unarchiveContact()` : archivage réversible.
- `listContacts()` et `searchContacts()` : liste, filtre et recherche locale.
- Inspecteur droit avec métadonnées et statut d’archivage.

## 05 — Agenda

Calendrier local sans synchronisation cloud automatique.

Outils :

- `createEvent()` : crée un événement.
- `getEvent()` : charge l’événement sélectionné.
- `updateEvent()` : modifie titre, description, lieu, dates et indicateur journée entière.
- `archiveEvent()` / `unarchiveEvent()` : archivage réversible.
- `listEvents()` et `searchEvents()` : liste et recherche locale.
- Navigation mois précédent/suivant.
- Sélection d’un jour, filtre des archives et liste des événements du jour.
- Inspecteur droit et jauge de densité de la journée.

## 06 — Fichiers / espaces de travail

Registre explicite de racines locales et indexation confinée.

Outils :

- `registerWorkspace()` : enregistre un chemin local avec libellé optionnel.
- `listWorkspaces()` : liste les espaces enregistrés.
- `indexWorkspace()` : indexe les fichiers autorisés de l’espace sélectionné.
- `indexWorkspaceFile()` : indexe explicitement un fichier relatif autorisé.
- `listIndexedFiles()` : liste les fichiers indexés et leur taille.
- `getIndexedFile()` : récupère le contenu indexé lorsque le parcours l’autorise.
- Sélection d’un workspace et d’un fichier.
- Indicateurs : fichiers indexés, fichiers ignorés, volume et isolation de la racine.
- Les traversals `..`, les chemins hors racine et les liens non autorisés sont refusés.
- L’audit ne reçoit pas le contenu brut des fichiers.

## 07 — Savoir

Recherche plein texte dans les fichiers indexés, sans synchronisation distante.

Outils :

- Filtre par workspace ou recherche globale.
- `searchKnowledge()` : recherche une requête dans l’index local.
- Sélection d’un résultat et aperçu du chemin, fichier, rang et extrait.
- `listWorkspaces()` : alimente le filtre des espaces.
- Jauge de pertinence et états explicites : attente, aucun résultat, résultat sélectionné.

## 08 — Système

Lecture de l’état matériel et logiciel de la machine locale.

Outils :

- `getSystemSnapshot()` : collecte CPU, mémoire, disques, système d’exploitation et processus.
- Filtrage par vue : global, CPU, mémoire/swap, disques, OS et processus.
- `getSystemTelemetry()` : résumé de télémétrie disponible au backend.
- Bouton d’actualisation de la capture.
- Jauges et instruments de charge CPU, mémoire et volumes.
- Source et horodatage affichés pour distinguer le natif Rust du fallback simulé.
- Lecture seule : aucune modification du noyau, des processus ou des volumes.

## 09 — Santé / diagnostic

Évaluation locale par règles de santé et conseils de remédiation non exécutés.

Outils :

- `runLocalDiagnostic()` : produit un statut normal, dégradé ou critique.
- Filtres par CPU, mémoire, disque, OS, processus et collecteur.
- Liste des anomalies détectées avec sévérité et métriques.
- Liste des conseils de remédiation, sans bouton de réparation automatique.
- Réévaluation manuelle.
- Score de santé et inspecteur avec source, horodatage, anomalies et politique lecture seule.

## 10 — Réseau

Découverte et diagnostic des interfaces réseau locales.

Outils :

- `getNetworkSnapshot()` : interfaces, adresses, état, routage et DNS.
- `getNetworkTelemetry()` : résumé des interfaces actives et octets reçus/émis.
- `runNetworkDiagnostic()` : évaluation locale de connectivité et de routage.
- `runDeepDiagnostic()` : diagnostic approfondi en lecture seule.
- Sélection d’une vue interface, connectivité/routage ou diagnostic profond.
- Affichage honnête des champs non disponibles et de la source collectée.
- Aucun changement d’adresse, proxy, pare-feu ou capture de paquets.

## 11 — Connexion

Découverte des capacités Wi-Fi/Bluetooth et opérations réseau encadrées.

Outils :

- `getNetworkConnectionCapabilities()` : capacités réelles de la plateforme.
- `getNetworkSnapshot()` / `runNetworkDiagnostic()` : état général nécessaire au contexte.
- Prévisualisation Wi-Fi/Bluetooth avant action.
- `previewNetworkConnection()` : décrit l’action et sa cible sans l’exécuter.
- `requestNetworkConnectionDraft()` : demande un jeton Trust=0.
- `confirmNetworkConnection()` : exécute seulement après confirmation explicite.
- Section de déchiffrement autorisé : `previewAuthorizedDecrypt()`, `requestAuthorizedDecryptDraft()` et `confirmAuthorizedDecrypt()`.
- Le déchiffrement exige une clé préexistante dans le coffre ; aucun cracking ni récupération de mot de passe.
- `runSecureTerminal()` : terminal lecture seule basé sur une allowlist stricte, sans shell intermédiaire.

## 12 — Images, Rêves et Voix

Studio de création local avec séparation claire des capacités réellement disponibles.

### Images

- `probeCreateServices()` : sonde ComfyUI et autres services locaux.
- `generateImageViaComfyui()` : met une génération locale en file si ComfyUI est disponible.
- Le prompt, la taille et le nombre d’étapes sont transmis à l’adaptateur local.
- Les états disponibles, refusés et en file d’attente sont affichés explicitement.

### Rêves

- `dreamSeed()` : produit une entrée onirique locale à partir d’une graine.
- Les rêves récents sont conservés dans la session d’interface.

### Voix

- `probeVoice()` : sonde séparément TTS et STT.
- L’interface affiche les capacités sans simuler une voix absente.

Le sous-module 3D/Unreal est marqué non migré et désactivé lorsqu’il ne possède aucune action reliée.

## 13 — Skills

Registre en lecture seule des compétences locales.

Outils :

- `listSkillsRegistry()` : liste nom, catégorie, description et chemin des skills.
- États de chargement, erreur et registre vide.
- Aucun bouton d’exécution automatique depuis cet onglet.

## 14 — Intégrations

Contrôles de présence locale pour GitHub et le mail, sans lecture de secret ni envoi.

Outils :

- `githubRepoStatus(path)` : vérifie si le chemin est un dépôt, sa branche, son avance et son retard.
- `mailConfigStatus()` : indique si une configuration IMAP/SMTP existe et quel coffre est utilisé, sans exposer le mot de passe.
- Tous les contrôles sont lecture seule.

## 15 — Ops / orchestration

Regroupe les capacités avancées d’inspection et de planification.

- **Vision / Sense / World** — `collectSensorsReport()` : caméras détectées, périphériques d’entrée, batterie et joignabilité du monde ; aucune capture ni transmission.
- **Deploy & Fleet** — `deployInventory()` : inventaire d’artefacts et cibles ; l’exécution effective reste indiquée comme non disponible si le backend ne la fournit pas.
- **Autopilot propose-only** — `autopilotPlan(goal)` : produit un plan descriptif à partir d’un objectif ; ne l’exécute pas.
- **Code Graph** — `codeGraphScan()` : inventorie les symboles du dépôt et signale les erreurs de scan.
- **3D / Unreal** — `studio3dReport()` : projets `.uproject`, exports mesh et état du pont éditeur ; aucun pont d’édition implicite.
- **Plugins** — `listPluginsRegistry()` : manifeste, version, description, permissions et outils ; le runtime Rust n’exécute pas automatiquement les plugins Python.

## Points à traiter dans les prochaines passes

- Le pont MCP catalogue maintenant skills, agents et métadonnées d’outils en lecture seule ; aucune fonction MCP ne lance automatiquement une action Gaia.
- Le profil de développement MCP regroupe `implement`, `tdd`, `code_review`, `code-review-graph` et `rag-query` dans `gaia_development_context` pour guider chaque passe de code.
- Pour l’activer, installer l’option Python `mcp` (`pip install -e '.[mcp]'`) puis lancer le serveur MCP local ; son écoute par défaut est limitée à `127.0.0.1`.
- La couche d’erreur visible et relançable est maintenant en place sur le shell et les actions principales ; il reste à enrichir les tests de ses cas d’échec.
- Notes et Contacts proposent désormais un export/import JSON local ; l’import recrée les entrées via SQLite et ne réutilise pas les identifiants du fichier.
- Agenda propose un rappel local à 15 minutes, mémorisé dans le stockage de l’interface ; il se déclenche seulement tant que Gaia reste ouverte, en attendant une notification système Tauri.
- Fichiers indexe déjà l’espace de travail explicitement ; une prochaine passe peut ajouter la prévisualisation du contenu et la réindexation fichier par fichier.
- Remplacer progressivement les libellés techniques anglais résiduels dans les métadonnées et les actions.
- Étendre les tests d’intégration aux onglets Skills, Intégrations et aux six sous-vues Ops.
- Valider visuellement les seuils responsive sur les dimensions de la fenêtre Tauri.
