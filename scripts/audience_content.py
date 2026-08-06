"""Contenu audience — présentations Famille & Entreprise (Gaia-Opal)."""
from __future__ import annotations

META: dict[str, dict] = {
    "family": {
        "tag": "Guide famille",
        "cover_title": "Gaia-Opal<br>pour la maison",
        "cover_sub": (
            "Votre assistant local en français — agenda, création, média, domotique. "
            "Sans cloud obligatoire, avec confirmations pour les actions sensibles."
        ),
        "pill": "🏠 Usage familial · Offline-first · Trust=0",
        "general_title": "Ga-ia à la maison",
        "general_lead": (
            "Gaia-Opal transforme votre PC en compagnon familial : parlez à Ga-ia comme à un proche, "
            "gérez le quotidien, créez des images ou objets 3D, surveillez la maison — le tout en local."
        ),
        "general_points": [
            ("🌱", "Simple par défaut", "Une page de chat — pas de liste intimidante de 21 apps."),
            ("🔒", "Sécurisé", "Wi-Fi, mail et domotique demandent votre accord explicite."),
            ("📴", "Hors-ligne possible", "Agenda, fichiers, 3D et voix fonctionnent sans Internet."),
            ("👨‍👩‍👧", "Pour tous", "Enfants, parents, seniors — langage courant, pas de code."),
        ],
        "audience_title": "Pour qui à la maison ?",
        "audience_items": [
            "Parents — agenda familial, rappels, mails simples",
            "Créatifs — images, rêves illustrés, pièces 3D imprimables",
            "Seniors — chat vocal, caméra, interface épurée",
            "Télétravail léger — Wi-Fi, documents, brief actualités",
        ],
        "modes_tip": (
            "Restez en mode simple au quotidien. Le mode expert sert aux réglages "
            "(Wi-Fi précis, domotique, caméras multiples)."
        ),
        "journey_title": "Une journée type en famille",
        "journey_steps": [
            ("☀", "Matin", "Lancer Gaia · « Qu'ai-je prévu aujourd'hui ? »"),
            ("🎨", "Après-midi", "« Crée une image… » · « Objet 3D : un porte-clés »"),
            ("🏠", "Soir", "« Liste domotique » · éteindre les lumières"),
            ("📷", "À tout moment", "Caméra & micro intégrés dans le chat"),
        ],
        "closing_title": "Prêt pour la maison",
        "closing_text": (
            "Lancez Lancer-GaiaOpal-Mode-Simple.bat — parlez à Ga-ia. "
            "Consultez ce guide module par module pour connaître les limites réelles."
        ),
        "pdf_label": "Gaia-Opal · Guide famille · v1.2",
        "filename": "Gaia-Opal-Presentation-Famille",
    },
    "enterprise": {
        "tag": "Guide entreprise",
        "cover_title": "Gaia-Opal<br>pour l'entreprise",
        "cover_sub": (
            "Assistant local, 21 modules métier — chat self-service, ops avancées, "
            "déploiement et flotte d'agents. Trust=0 par défaut, audit Autopilot."
        ),
        "pill": "🏢 Équipes & IT · On-prem · Conformité Trust",
        "general_title": "Ga-ia en entreprise",
        "general_lead": (
            "Gaia-Opal unifie support utilisateur (mode simple) et opérations (mode expert) : "
            "RAG documents, déploiement Openship, fleet Orca, diagnostic cluster, graphe de code."
        ),
        "general_points": [
            ("💬", "Self-service", "Mode chat pour 80 % des demandes utilisateurs."),
            ("🚀", "Ops", "Autopilot, Deploy, Fleet — avec garde-fous et audit."),
            ("🔐", "Trust=0", "Mutations sensibles : jeton de confirmation ou Autopilot ON."),
            ("📊", "Traçabilité", "Audit JSONL, Terminal ToolRegistry, Santé cluster."),
        ],
        "audience_title": "Cas d'usage métier",
        "audience_items": [
            "Support N1 — chat NL, RAG docs internes, agenda équipe",
            "DevOps — deploy SSH/rsync, fleet parallèle, Code Graph",
            "IT / infra — Wi-Fi, santé nœuds, diagnostic, Terminal",
            "Direction — briefs WorldMonitor, mails brouillon validés",
        ],
        "modes_tip": (
            "Utilisateurs métier : mode simple. Admins et ops : mode expert + modules Agent & Technique."
        ),
        "journey_title": "Workflow entreprise type",
        "journey_steps": [
            ("📋", "Matin", "Brief monde · overview agenda équipe"),
            ("🔍", "Journée", "RAG « procédure VPN » · diagnostic nœud"),
            ("🚀", "Release", "Enqueue deploy · Autopilot ON · audit"),
            ("📧", "Communication", "Brouillon mail · confirmation avant envoi"),
        ],
        "trust_title": "Modèle Trust & conformité",
        "trust_points": [
            "Trust=0 (défaut) — chat et UI manuelle : confirmations pour mail, Wi-Fi, deploy.",
            "Trust=1 — Autopilot ON uniquement : allowlist stricte (deploy, fleet, wifi_force…).",
            "Audit — data/autopilot/audit.jsonl trace chaque cycle agent.",
            "Cloud opt-in — HF Spaces (OCR, image) désactivé sauf gaia.json explicite.",
            "Kill-switch — arrêt d'urgence Autopilot depuis l'UI.",
        ],
        "closing_title": "Déploiement & support",
        "closing_text": (
            "Lancer-GaiaOpal-Mode-Expert.bat pour les ops. "
            "Ollama local recommandé. Backends réels : Wi-Fi Windows/netsh, Openship SSH, RAG local."
        ),
        "pdf_label": "Gaia-Opal · Guide entreprise · v1.2",
        "filename": "Gaia-Opal-Presentation-Entreprise",
    },
}

# Ordre des slides modules par audience
MODULE_ORDER: dict[str, list[str]] = {
    "family": [
        "cube", "chat", "agenda", "mail", "network", "files",
        "dreams", "studio3d", "voice", "vision", "home", "sense", "world",
        "autopilot", "skills", "health", "terminal", "github",
        "codegraph", "deploy", "fleet",
    ],
    "enterprise": [
        "cube", "chat", "dreams", "studio3d", "voice",
        "agenda", "mail", "files", "network",
        "home", "sense", "world", "vision",
        "autopilot", "skills", "fleet", "deploy",
        "terminal", "codegraph", "health", "github",
    ],
}

# Surcharges par module et audience (headline, possibilities, limits, demo_note)
MODULES: dict[str, dict[str, dict]] = {
    "cube": {
        "family": {
            "headline": "Votre salon numérique — chat Ga-ia sans liste d'apps.",
            "possibilities": [
                "Démarrage en mode simple : une seule fenêtre conviviale.",
                "Suggestions cliquables : agenda, image, caméra, Wi-Fi.",
                "Panneau média intégré (caméra + micro).",
            ],
            "limits": [
                "Pas de sidebar 21 modules — passez en expert si besoin.",
                "Nécessite Python 3.11 + PyQt6 sur le PC familial.",
            ],
        },
        "enterprise": {
            "headline": "Point d'entrée utilisateur — réduit la charge support.",
            "possibilities": [
                "Interface unique pour utilisateurs non techniques.",
                "Bascule expert pour admins sans redémarrer l'app.",
                "Mémorisation du mode UI (novice/expert).",
            ],
            "limits": [
                "Cube masqué en mode expert — navigation via sidebar.",
                "Pas d'SSO intégré en v1.2 — session locale.",
            ],
        },
    },
    "chat": {
        "family": {
            "headline": "Parlez à Ga-ia comme à un membre de la famille.",
            "possibilities": [
                "Français naturel — route vers les bons modules.",
                "Bulles Réflexion puis Réponse — compréhensible pour tous.",
                "Ollama local — données restent sur votre PC.",
            ],
            "limits": [
                "Pas d'envoi mail ni connexion Wi-Fi directe depuis le chat (Trust=0).",
                "Qualité des réponses liée au modèle Ollama installé.",
            ],
        },
        "enterprise": {
            "headline": "Self-service NL — réduit les tickets N1.",
            "possibilities": [
                "Routage automatique vers 21 modules.",
                "Commandes !outil pour power users.",
                "Injection skills SKILL.md dans le contexte Ollama.",
            ],
            "limits": [
                "TRUST_BLOCKED_TOOLS — deploy/mail/wifi mutatifs bloqués en chat.",
                "Pas de RBAC multi-utilisateur — poste local.",
            ],
        },
    },
    "agenda": {
        "family": {
            "headline": "Agenda familial — rappels et tâches du foyer.",
            "possibilities": [
                "Ajouter tâches avec heure et rappel.",
                "Overview IA de la journée en langage simple.",
                "Données locales persistantes — pas de compte cloud.",
            ],
            "limits": [
                "Pas de sync Google/Outlook Calendar en v1.2.",
                "Suppression sans undo — ré-ajout manuel.",
            ],
        },
        "enterprise": {
            "headline": "Planning quotidien équipe — local et rapide.",
            "possibilities": [
                "CRUD tâches · catégories · rappels.",
                "Overview synthétique pour stand-up.",
                "Export JSON via vue Brut.",
            ],
            "limits": [
                "Pas de calendrier partagé multi-postes.",
                "Persistance fichier local GAIA_BASE/data.",
            ],
        },
    },
    "mail": {
        "family": {
            "headline": "Courriel sécurisé — brouillon puis validation parentale.",
            "possibilities": [
                "Rédiger un mail en langage courant via le chat.",
                "Brouillon avant envoi — idéal pour contrôle familial.",
                "Microsoft Graph OAuth (QR) si configuré.",
            ],
            "limits": [
                "Envoi impossible sans dialogue de confirmation (Trust=0).",
                "SMTP/Graph doit être configuré — pas de compte par défaut.",
            ],
        },
        "enterprise": {
            "headline": "Courriel professionnel avec double validation.",
            "possibilities": [
                "Brouillon · boîte · réponse/transfert Graph.",
                "confirm_token HMAC single-use TTL 300s.",
                "Traçabilité : pas d'envoi silencieux depuis le chat.",
            ],
            "limits": [
                "Autopilot seul peut mail_confirm_send (allowlist).",
                "Pas de DLP intégré — politique mail externe requise.",
            ],
        },
    },
    "network": {
        "family": {
            "headline": "Wi-Fi et Bluetooth — connecter la maison.",
            "possibilities": [
                "Scanner réseaux · voir signal dBm.",
                "Connexion Wi-Fi réelle (Windows netsh).",
                "« Scanne le Wi-Fi » en mode simple.",
            ],
            "limits": [
                "Chaque connexion demande confirmation (+ mot de passe).",
                "Option Forcer = dialogue supplémentaire obligatoire.",
            ],
        },
        "enterprise": {
            "headline": "Gestion réseau poste — Wi-Fi/BT backends réels.",
            "possibilities": [
                "Backend windows/netsh affiché dans l'UI.",
                "Toggle Trust=1 lie Autopilot pour ops réseau.",
                "Scan BT · appairage avec confirmation.",
            ],
            "limits": [
                "wifi_force uniquement via Autopilot ON.",
                "Pas de gestion switch/routeur entreprise.",
            ],
        },
    },
    "files": {
        "family": {
            "headline": "Vos documents à la maison — recherche intelligente.",
            "possibilities": [
                "Indexer photos, PDF, notes du foyer.",
                "Question en français : « budget vacances ».",
                "100 % local par défaut.",
            ],
            "limits": [
                "OCR cloud (HF) = opt-in explicite dans gaia.json.",
                "Index à reconstruire si dossiers déplacés.",
            ],
        },
        "enterprise": {
            "headline": "RAG documentaire — procédures et knowledge base.",
            "possibilities": [
                "Index corpus interne · scores de pertinence.",
                "Snapshots et archives.",
                "Chemins sources affichés dans les résultats.",
            ],
            "limits": [
                "hf_spaces_enabled requis pour OCR HF cloud.",
                "Pas d'ACL par dossier — index global poste.",
            ],
        },
    },
    "dreams": {
        "family": {
            "headline": "Rêves et illustrations — créativité familiale.",
            "possibilities": [
                "Cycles oniriques texte de Gaia.",
                "Illustrer → PNG local (SD-Turbo si GPU).",
                "Partager l'image générée avec la famille.",
            ],
            "limits": [
                "GPU recommandé — erreur claire si diffusers absent.",
                "Image HF cloud = opt-in uniquement.",
            ],
        },
        "enterprise": {
            "headline": "Génération créative locale — marketing léger.",
            "possibilities": [
                "dream_cycle JSON · historique.",
                "Illustration locale sans fuite cloud.",
                "Intégration NL via chat.",
            ],
            "limits": [
                "Pas de droits d'auteur garantis sur les images.",
                "HF haute qualité = opt-in + réseau sortant.",
            ],
        },
    },
    "studio3d": {
        "family": {
            "headline": "Impression 3D — vis, jouets, pièces maison.",
            "possibilities": [
                "Prompt texte → fichier STL local.",
                "CadQuery sur le PC — pas de compte en ligne.",
                "« Objet 3D : une étagère » en mode simple.",
            ],
            "limits": [
                "Qualité dépend du prompt et de CadQuery.",
                "Mesh HF cloud = opt-in.",
            ],
        },
        "enterprise": {
            "headline": "Prototypage rapide — pièces techniques STL.",
            "possibilities": [
                "Export models/*.stl traçable.",
                "Génération via NL ou panneau dédié.",
                "Backend real si CadQuery installé.",
            ],
            "limits": [
                "Pas de CAO paramétrique avancée (assemblages).",
                "Mesh HF pour meshes complexes = cloud opt-in.",
            ],
        },
    },
    "voice": {
        "family": {
            "headline": "Ga-ia vous parle — accessibilité et fun.",
            "possibilities": [
                "Synthèse vocale locale (TTS).",
                "Liste micros et enceintes.",
                "« Dis bonjour Gaia » en mode simple.",
            ],
            "limits": [
                "STT cloud (HF) = opt-in.",
                "Qualité voix dépend du moteur local installé.",
            ],
        },
        "enterprise": {
            "headline": "TTS local — annonces et accessibilité poste.",
            "possibilities": [
                "speak() sans confirm_token (non destructif).",
                "Énumération périphériques audio.",
                "Intégration agents vocaux (gaia_agents).",
            ],
            "limits": [
                "Pas de téléphonie intégrée.",
                "Transcription HF = opt-in cloud.",
            ],
        },
    },
    "vision": {
        "family": {
            "headline": "Caméras — garder un œil sur la maison.",
            "possibilities": [
                "Liste caméras USB · aperçu live (mode simple).",
                "Détection présence locale.",
                "Seuil facial calibrable.",
            ],
            "limits": [
                "Pas d'enregistrement cloud par défaut.",
                "Scène HF (description cloud) = opt-in.",
            ],
        },
        "enterprise": {
            "headline": "Vision locale — présence et sécurité périmètre.",
            "possibilities": [
                "USB cameras · statut présence booléen.",
                "Intégration goal Autopilot pour alertes.",
                "Chargement différé des périphériques.",
            ],
            "limits": [
                "Pas de VMS enterprise (Genetec, etc.).",
                "hf_scene_describe = cloud opt-in.",
            ],
        },
    },
    "home": {
        "family": {
            "headline": "Domotique — lumières et prises du foyer.",
            "possibilities": [
                "Lister appareils connectés.",
                "Toggle explicite on/off — pas de surprise.",
                "« Liste domotique » depuis le chat.",
            ],
            "limits": [
                "Chaque action demande un clic Toggle.",
                "Nécessite domotic/Home Assistant configuré.",
            ],
        },
        "enterprise": {
            "headline": "Contrôle domotique bureaux — actions explicites.",
            "possibilities": [
                "entity_id · états en temps réel.",
                "Pas d'automatisation silencieuse (sécurité).",
                "Scénarios via goal Autopilot possible.",
            ],
            "limits": [
                "Pas de scènes multi-sites centralisées.",
                "Configuration domotic.py requise.",
            ],
        },
    },
    "sense": {
        "family": {
            "headline": "Présence pièce — savoir si quelqu'un est là.",
            "possibilities": [
                "Détection via Wi-Fi CSI (ESP32 RuView).",
                "Nom de pièce personnalisable (salon, chambre).",
                "Message honnête si capteur absent.",
            ],
            "limits": [
                "Matériel ESP32 RuView requis pour le « réel ».",
                "Lecture seule — pas de commande domotique directe.",
            ],
        },
        "enterprise": {
            "headline": "RuView CSI — présence sans caméra (bureaux).",
            "possibilities": [
                "Onboard docker-demo RuView.",
                "claim_check / Monitor avancé.",
                "Intégration Autopilot pour automatisation.",
            ],
            "limits": [
                "SIM si matériel absent — pas de faux « réel ».",
                "Précision dépend du déploiement capteurs.",
            ],
        },
    },
    "world": {
        "family": {
            "headline": "Actualités — brief monde en français.",
            "possibilities": [
                "Flux RSS réels (monde, tech, énergie).",
                "Cache offline si hors connexion.",
                "« Brief monde » en une phrase.",
            ],
            "limits": [
                "Lecture seule — pas de publication.",
                "Réseau requis pour refresh hors cache.",
            ],
        },
        "enterprise": {
            "headline": "Veille géopolitique et tech — WorldMonitor.",
            "possibilities": [
                "Catégories world/tech/energy · filtre pays.",
                "Cache local pour continuité.",
                "Export JSON pour comité de direction.",
            ],
            "limits": [
                "Sources RSS publiques — pas de flux payants intégrés.",
                "Pas d'alertes push automatiques.",
            ],
        },
    },
    "autopilot": {
        "family": {
            "headline": "Mode autonome — déléguer des tâches (avec prudence).",
            "possibilities": [
                "Case à cocher dans le chat familial.",
                "Objectifs en français : « génère une image… ».",
                "Kill-switch d'urgence.",
            ],
            "limits": [
                "OFF par défaut — à activer consciemment.",
                "ON = Trust=1 : certaines actions sans re-clic.",
                "Supervision parentale recommandée.",
            ],
        },
        "enterprise": {
            "headline": "Autopilot — boucle agent pour ops.",
            "possibilities": [
                "File d'objectifs · audit.jsonl.",
                "allowlist stricte : deploy, fleet, wifi_force…",
                "Badge sidebar « Autopilot ON ».",
            ],
            "limits": [
                "Try deploy direct UI bloqué — enqueue + ON.",
                "Trust=1 — politique sécurité à valider en comité.",
            ],
        },
    },
    "skills": {
        "family": {
            "headline": "Compétences Ga-ia — découvrir ce qu'elle sait faire.",
            "possibilities": [
                "Parcourir les SKILL.md locaux.",
                "Recherche par mot-clé.",
                "Consultation seule — sans risque.",
            ],
            "limits": [
                "Ne exécute pas les skills — le chat les utilise.",
                "Contenu = fichiers locaux du projet.",
            ],
        },
        "enterprise": {
            "headline": "Hub Agent Skills — gouvernance des compétences.",
            "possibilities": [
                "Lister / matcher skills métier.",
                "Corps SKILL.md pour revue conformité.",
                "Mode ADHD pour prompts action-first.",
            ],
            "limits": [
                "Lecture seule dans le hub.",
                "Exécution via chat Ollama — pas de sandbox séparée.",
            ],
        },
    },
    "fleet": {
        "family": {
            "headline": "Flotte d'agents — usage avancé (rare en famille).",
            "possibilities": [
                "Plusieurs objectifs en parallèle (si Ollama OK).",
                "Enqueue via panneau expert.",
            ],
            "limits": [
                "Try spawn bloqué — Autopilot ON obligatoire.",
                "Consommation CPU/RAM élevée.",
                "Non recommandé pour usage enfant.",
            ],
        },
        "enterprise": {
            "headline": "Fleet Orca — parallélisation d'objectifs.",
            "possibilities": [
                "Multi-goals · status fleet.",
                "orca_spawn via agent_loop Trust=1.",
                "Orchestration pour releases complexes.",
            ],
            "limits": [
                "Enqueue + Autopilot ON uniquement.",
                "Dépend de la capacité Ollama/GPU du cluster.",
            ],
        },
    },
    "deploy": {
        "family": {
            "headline": "Déploiement — hors scope familial standard.",
            "possibilities": [
                "Consulter statut Openship (lecture).",
                "Lister projets disponibles.",
            ],
            "limits": [
                "Deploy réel = Autopilot ON + cible SSH configurée.",
                "Try deploy bouton UI bloqué (Trust=0).",
                "Réservé aux utilisateurs avancés / IT maison.",
            ],
        },
        "enterprise": {
            "headline": "Deploy Openship — SSH/rsync production.",
            "possibilities": [
                "openship_status · openship_list.",
                "Enqueue deploy → Autopilot exécute.",
                "Cibles dans state/openship_targets.json.",
            ],
            "limits": [
                "Pas de deploy one-click sans Autopilot.",
                "Credentials SSH à sécuriser hors repo.",
            ],
        },
    },
    "terminal": {
        "family": {
            "headline": "Terminal outils — réservé aux utilisateurs avertis.",
            "possibilities": [
                "Appeler un outil par nom (ex. agenda_list).",
                "Args JSON · réponse structurée.",
            ],
            "limits": [
                "Outils mutatifs bloqués (wifi_connect, deploy…).",
                "Anti-RCE : pas de module.function.",
                "Non adapté aux enfants.",
            ],
        },
        "enterprise": {
            "headline": "Terminal ToolRegistry — intégration et debug.",
            "possibilities": [
                "Appel direct tout outil du registre.",
                "JSON ok/err normé pour scripts.",
                "Debug avant intégration chat.",
            ],
            "limits": [
                "Même garde-fous Trust que le chat.",
                "openship_deploy/orca_spawn → Autopilot.",
            ],
        },
    },
    "codegraph": {
        "family": {
            "headline": "Graphe de code — peu utile en famille.",
            "possibilities": [
                "Visualiser dépendances si projet dev maison.",
            ],
            "limits": [
                "Analyse locale uniquement — ne modifie pas le code.",
                "Orienté développeurs.",
            ],
        },
        "enterprise": {
            "headline": "Code Graph — impact radius avant merge.",
            "possibilities": [
                "Build graphe · impact · context review.",
                "Backend real · liste fichiers impactés.",
                "Réduit risque régression.",
            ],
            "limits": [
                "Heuristique — pas de substitute aux tests CI.",
                "Chemins hors repo refusés.",
            ],
        },
    },
    "health": {
        "family": {
            "headline": "Santé du PC — diagnostiquer l'ordinateur familial.",
            "possibilities": [
                "CPU, RAM, disque — snapshot instantané.",
                "Liste nœuds RJ45 si cluster maison.",
            ],
            "limits": [
                "Lecture seule — ne répare pas automatiquement.",
                "Cluster = optionnel (souvent 1 seul PC).",
            ],
        },
        "enterprise": {
            "headline": "Santé cluster — monitoring Gaia-OS.",
            "possibilities": [
                "Nœuds online/offline · telemetry.",
                "Stack OS backends real/partial.",
                "Diagnostic avant intervention NOC.",
            ],
            "limits": [
                "Pas de ticketing ITSM intégré.",
                "Alerting externe à configurer.",
            ],
        },
    },
    "github": {
        "family": {
            "headline": "GitHub — chercher des projets open source.",
            "possibilities": [
                "Recherche repos publics.",
                "Métadonnées : stars, description, URL.",
            ],
            "limits": [
                "Lecture API publique — réseau requis.",
                "Pas de clone/push/PR depuis l'app.",
            ],
        },
        "enterprise": {
            "headline": "GitHub — veille repos et métadonnées.",
            "possibilities": [
                "search_repos · repo_info.",
                "Intégration revue de dépendances.",
            ],
            "limits": [
                "Pas d'authentification GitHub Actions.",
                "Lecture seule — pas d'écriture.",
            ],
        },
    },
}
