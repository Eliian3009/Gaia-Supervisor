"""Données curriculaires — formation développeur ultra-complète (sources officielles, en français)."""
from __future__ import annotations

from html import escape

# ── CS50P — semaines officielles (cs50.harvard.edu/python) ──────────────────

CS50P_WEEKS = [
    {
        "week": 0,
        "title": "Fonctions et variables",
        "url": "https://cs50.harvard.edu/python/weeks/0/",
        "topics": ["Fonctions", "Arguments", "Effets de bord", "Valeurs de retour", "Variables", "Commentaires", "Pseudo-code", "Chaînes de caractères", "Entiers", "Décimaux", "def", "Portée", "return"],
        "skills": ["Écrire des fonctions réutilisables", "Lire des messages d'erreur", "Utiliser le mode interactif Python"],
        "deliverable": "Série de problèmes : fonctions simples, conversion de types, formatage de chaînes",
        "hours": "8 à 12 h",
    },
    {
        "week": 1,
        "title": "Conditions",
        "url": "https://cs50.harvard.edu/python/weeks/1/",
        "topics": ["if / elif / else", "Comparaisons", "Opérateurs logiques", "Booléens", "Indentation", "match (Python 3.10+)"],
        "skills": ["Modéliser des décisions", "Valider des entrées utilisateur"],
        "deliverable": "Problèmes : jeux de devinettes, calculs conditionnels, validation",
        "hours": "8 à 12 h",
    },
    {
        "week": 2,
        "title": "Boucles",
        "url": "https://cs50.harvard.edu/python/weeks/2/",
        "topics": ["while", "for", "range()", "Listes", "Dictionnaires (introduction)", "break / continue"],
        "skills": ["Itérer sur des collections", "Éviter les boucles infinies"],
        "deliverable": "Problèmes : traitement de listes, génération de motifs, agrégations",
        "hours": "10 à 14 h",
    },
    {
        "week": 3,
        "title": "Exceptions",
        "url": "https://cs50.harvard.edu/python/weeks/3/",
        "topics": ["try / except / else / finally", "ValueError", "Gestion d'erreurs", "Validation robuste"],
        "skills": ["Programmer de façon défensive", "Rédiger des messages d'erreur clairs"],
        "deliverable": "Problèmes : analyseurs tolérants aux erreurs, menus interactifs",
        "hours": "8 à 12 h",
    },
    {
        "week": 4,
        "title": "Bibliothèques",
        "url": "https://cs50.harvard.edu/python/weeks/4/",
        "topics": ["import", "Modules", "random", "statistics", "requests (introduction)", "Paquets", "pip"],
        "skills": ["Réutiliser l'écosystème Python", "Lire la documentation officielle"],
        "deliverable": "Problèmes : scripts utilisant des bibliothèques standard et tierces",
        "hours": "10 à 14 h",
    },
    {
        "week": 5,
        "title": "Tests unitaires",
        "url": "https://cs50.harvard.edu/python/weeks/5/",
        "topics": ["pytest / unittest", "assert", "Tests de régression", "Couverture des cas limites"],
        "skills": ["Écrire des tests avant ou après le code", "Déboguer à l'aide des tests"],
        "deliverable": "Problèmes : fonctions testées automatiquement",
        "hours": "10 à 14 h",
    },
    {
        "week": 6,
        "title": "Fichiers (entrées / sorties)",
        "url": "https://cs50.harvard.edu/python/weeks/6/",
        "topics": ["open()", "with", "CSV", "JSON", "Lecture et écriture", "Encodage UTF-8"],
        "skills": ["Persister des données", "Analyser des formats structurés"],
        "deliverable": "Problèmes : analyse de fichiers CSV/JSON, génération de rapports",
        "hours": "10 à 14 h",
    },
    {
        "week": 7,
        "title": "Expressions régulières",
        "url": "https://cs50.harvard.edu/python/weeks/7/",
        "topics": ["re", "Motifs", "Groupes", "re.search / re.findall", "Validation de formats"],
        "skills": ["Extraire des données d'un texte", "Nettoyer des entrées"],
        "deliverable": "Problèmes : validateurs de courriel, extraction de motifs",
        "hours": "8 à 12 h",
    },
    {
        "week": 8,
        "title": "Programmation orientée objet",
        "url": "https://cs50.harvard.edu/python/weeks/8/",
        "topics": ["class", "__init__", "self", "Méthodes", "Héritage", "Propriétés", "dataclasses (introduction)"],
        "skills": ["Modéliser des domaines métier", "Encapsuler l'état"],
        "deliverable": "Problèmes : classes métier (comptes, inventaires, jeux)",
        "hours": "12 à 16 h",
    },
    {
        "week": 9,
        "title": "Pour finir — synthèse",
        "url": "https://cs50.harvard.edu/python/weeks/9/",
        "topics": ["Ensembles (set)", "Dictionnaires avancés", "Fonctions lambda", "map / filter", "Compréhensions de listes", "Projet final"],
        "skills": ["Synthèse du parcours", "Projet autonome structuré"],
        "deliverable": "Projet final CS50P (application complète au choix)",
        "hours": "15 à 25 h",
    },
]

FCC_BASE = "https://www.freecodecamp.org/learn/scientific-computing-with-python"

FCC_MODULES = [
    ("Bases de Python", "introduction-to-python-basics", "Variables, types, opérateurs, entrées et sorties", "15 à 20 h"),
    ("Boucles et séquences", "learn-python-loops-and-sequences", "for, while, listes, tuples, chaînes", "20 à 25 h"),
    ("Dictionnaires et ensembles", "learn-python-dictionaries-and-sets", "Dictionnaires, ensembles, structures associatives", "15 à 20 h"),
    ("Gestion des erreurs", "learn-error-handling-in-python", "try/except, lever des exceptions", "10 à 15 h"),
    ("Classes et objets", "learn-python-classes-and-objects", "Programmation orientée objet, attributs, méthodes", "20 à 25 h"),
    ("Programmation orientée objet avancée", "introduction-to-oop-in-python", "Héritage, polymorphisme, encapsulation", "15 à 20 h"),
    ("Structures de données linéaires", "introduction-to-linear-data-structures-in-python", "Piles, files, listes chaînées", "20 à 25 h"),
    ("Algorithmes", "learn-algorithms-in-python", "Tri, recherche, complexité", "25 à 30 h"),
    ("Graphes et arbres", "learn-graphs-and-trees-in-python", "Parcours, arbres binaires", "25 à 30 h"),
    ("Programmation dynamique", "learn-dynamic-programming-in-python", "Mémoïsation, sous-problèmes", "20 à 25 h"),
]

FCC_CERT_PROJECTS = [
    ("Formatteur arithmétique", "Formater des opérations arithmétiques sur plusieurs lignes", "Fonctions, boucles, formatage"),
    ("Calculateur de temps", "Additionner des durées et calculer le jour de la semaine", "Dates, exceptions, logique"),
    ("Application de budget", "Catégoriser des dépenses et produire des rapports", "Classes, encapsulation, rapports"),
    ("Calculateur d'aire de polygone", "Calculer aires et périmètres de polygones", "Héritage, formules mathématiques"),
    ("Calculateur de probabilités", "Simuler des tirages et estimer des probabilités", "Classes, aléatoire, statistiques"),
]

FCC_LEGACY_PY4E = [
    "Pourquoi programmer ?", "Variables et expressions", "Exécution conditionnelle", "Fonctions",
    "Boucles et itérations", "Chaînes de caractères", "Fichiers", "Listes", "Dictionnaires",
    "Tuples", "Expressions régulières", "Programmation réseau", "Services web",
    "Programmation orientée objet", "Bases de données", "Visualisation de données",
]

PBL_CATALOG = [
    ("Débutant", [
        ("Calculatrice en ligne de commande", "Interface en terminal, fonctions, conditions"),
        ("Liste de tâches", "Fichiers JSON, création / lecture / mise à jour / suppression"),
        ("Jeu du pendu", "Chaînes, boucles, aléatoire"),
        ("Convertisseur d'unités", "Fonctions, validation des entrées"),
        ("Générateur de mots de passe", "Aléatoire, chaînes, sécurité de base"),
    ]),
    ("Intermédiaire", [
        ("Interface REST avec Flask", "HTTP, JSON, routes, méthodes"),
        ("Interface REST avec FastAPI", "Typage, documentation automatique, asynchrone (introduction)"),
        ("Extracteur web", "Requêtes HTTP, analyse HTML, export CSV"),
        ("Bot Discord", "Interface tierce, événements, asynchrone"),
        ("Tableau de bord météo", "Interface externe, cache, affichage"),
        ("Gestionnaire de contacts", "SQLite, opérations CRUD, interface terminal ou web"),
    ]),
    ("Avancé", [
        ("Moteur de recherche miniature", "Indexation, classement basique"),
        ("Système de recommandation", "Données, similarité, apprentissage automatique (introduction)"),
        ("Plateforme de blogs", "Authentification, base de données, modèles"),
        ("Pipeline de données (ETL)", "Extraction, transformation, chargement"),
        ("Chat en temps réel", "WebSockets, concurrence"),
    ]),
]

BYOX_TRACKS = [
    ("Fondations système", "Intermédiaire", [
        ("Interpréteur de commandes", "Processus, fork, analyse syntaxique", "1 à 3 sem."),
        ("Git simplifié", "Objets Git, validations, branches", "2 à 4 sem."),
        ("SQLite / base de données", "Stockage, requêtes, persistance", "2 à 4 sem."),
    ]),
    ("Réseau et services", "Intermédiaire avancé", [
        ("Serveur HTTP", "Sockets, requêtes HTTP, routage", "1 à 2 sem."),
        ("Redis", "Structures en mémoire, protocole RESP", "2 à 3 sem."),
        ("Répartiteur de charge", "Répartition, vérifications d'état", "1 à 2 sem."),
    ]),
    ("Langages et compilation", "Avancé", [
        ("Interpréteur Lisp", "Arbre syntaxique, évaluation, environnements", "3 à 6 sem."),
        ("Compilateur (sous-ensemble)", "Analyse lexicale, analyse syntaxique, génération de code", "4 à 8 sem."),
        ("Conteneur (type Docker)", "Espaces de noms, images, isolation", "3 à 5 sem."),
    ]),
    ("Spécialisations", "Avancé", [
        ("Chaîne de blocs", "Blocs, preuve de travail", "2 à 4 sem."),
        ("Moteur de recherche", "Exploration, index, classement", "4 à 6 sem."),
        ("BitTorrent", "Pair à pair, protocole, fragments", "3 à 5 sem."),
    ]),
]

GIT_OH_MY = [
    ("Introduction", "Validations et historique visuel", "30 min"),
    ("Branches", "Créer et fusionner des branches", "45 min"),
    ("Dépôts distants", "Notion de dépôt distant (introduction)", "30 min"),
    ("États de l'arbre de travail", "Zone d'indexation, modifications", "45 min"),
    ("Niveau final", "Synthèse des mécanismes Git", "30 min"),
]

GIT_LGB_LEVELS = [
    ("main", "Introduction", "Validations, branches, fusion de base", "30 min"),
    ("rampup1", "Montée en puissance 1", "Rebase (introduction), HEAD", "45 min"),
    ("rampup2", "Montée en puissance 2", "HEAD détaché, références", "45 min"),
    ("merge1", "Fusion 1", "Fusion, conflits simples", "1 h"),
    ("merge2", "Fusion 2", "Stratégies de fusion", "1 h"),
    ("merge3", "Fusion 3", "Conflits complexes", "1 h"),
    ("rebase", "Rebase", "Rebase interactif, historique lisible", "1 à 2 h"),
    ("remote", "Dépôts distants", "push, pull, fetch", "1 h"),
    ("remoteAdvanced", "Distant avancé", "Branches de suivi, demandes de fusion", "1 h"),
]

SD_PHASES = [
    ("Phase 1 — Fondations (semaines 1 à 2)", [
        "Performance et scalabilité", "Latence et débit", "Disponibilité et cohérence",
        "Théorème CAP", "Modèles de cohérence (faible, éventuelle, forte)",
    ]),
    ("Phase 2 — Infrastructure (semaines 3 à 4)", [
        "DNS", "Réseau de diffusion de contenu (push / pull)", "Répartiteur de charge (couche 4 / couche 7)",
        "Proxy inverse", "Montée en charge horizontale", "Modèles de disponibilité",
    ]),
    ("Phase 3 — Application (semaines 5 à 6)", [
        "Couche application", "Microservices", "Découverte de services",
        "Communication : TCP, UDP, RPC, REST", "Files de messages et files de tâches",
    ]),
    ("Phase 4 — Données (semaines 7 à 8)", [
        "SGBDR : réplication maître-esclave et maître-maître", "Fédération, partitionnement",
        "Dénormalisation, optimisation SQL", "NoSQL : clé-valeur, document, colonnes, graphe",
        "SQL ou NoSQL — critères de choix",
    ]),
    ("Phase 5 — Performance (semaines 9 à 10)", [
        "Stratégies de cache (cache en regard, écriture synchrone, écriture différée)",
        "Cache client, CDN, serveur web, base de données, application",
        "Asynchronisme, contre-pression", "Sécurité applicative",
    ]),
    ("Phase 6 — Entretiens (semaines 11 à 12)", [
        "Méthode en quatre étapes (besoins, conception haut niveau, composants, mise à l'échelle)",
        "Calculs d'ordre de grandeur (latences, puissances de 2)", "Études de cas réelles",
        "Fiches mémoire Anki", "Questions d'entretien avec solutions",
    ]),
]

SD_INTERVIEW_CASES = [
    ("Raccourcisseur d'URL (Pastebin / Bit.ly)", "Hachage, base de données, redirection"),
    ("Fil d'actualité Twitter / Facebook", "Diffusion, cache, fil chronologique"),
    ("Robot d'indexation web", "Exploration, file d'URL, déduplication"),
    ("Agrégateur financier (Mint)", "Interfaces tierces, synchronisation, sécurité"),
    ("Graphe social", "Graphes, recommandations, partitionnement"),
    ("Cache clé-valeur pour moteur de recherche", "Partitionnement, cohérence, éviction"),
    ("Classement des ventes Amazon", "Compteurs, agrégation, fenêtres temporelles"),
    ("Système à millions d'utilisateurs sur AWS", "Mise à l'échelle automatique, multi-zones, supervision"),
]

YEAR_PROGRAM = [
    ("Mois 1", "Fondations Python", "CS50P semaines 0 à 2 et Oh My Git !", "Variables jusqu'aux boucles, premières validations Git"),
    ("Mois 2", "Python structuré", "CS50P semaines 3 à 5 et freeCodeCamp modules 1 à 3", "Exceptions, bibliothèques, tests"),
    ("Mois 3", "Python et données", "CS50P semaines 6 à 8 et freeCodeCamp modules 4 à 6", "Fichiers, expressions régulières, programmation orientée objet"),
    ("Mois 4", "Projet et Git avancé", "CS50P semaine 9, Apprendre les branches Git, apprentissage par projets (projet 1)", "Projet final CS50P, interface REST"),
    ("Mois 5", "Algorithmes", "freeCodeCamp modules 7 à 10 et apprentissage par projets (projet 2)", "Structures de données, algorithmes"),
    ("Mois 6", "Certification freeCodeCamp", "Cinq projets de certification et dossier de réalisations", "Certificat freeCodeCamp obtenu"),
    ("Mois 7", "Web et déploiement", "CS50 Web (partie 1) et apprentissage par projets (projet 3)", "HTML, CSS, JavaScript, déploiement"),
    ("Mois 8", "Profondeur technique", "Construisez votre propre X — interpréteur de commandes ou Git", "Compréhension des systèmes"),
    ("Mois 9", "Réseau", "Construisez votre propre X — serveur HTTP ou Redis", "Services et protocoles"),
    ("Mois 10", "Conception — phases 1 à 3", "Guide de conception de systèmes : fondations et infrastructure", "Scalabilité, CDN, répartiteur de charge"),
    ("Mois 11", "Conception — phases 4 à 6", "Guide de conception de systèmes : données et entretiens", "Bases de données, cache, cas d'usage"),
    ("Mois 12", "Synthèse professionnelle", "Dossier de réalisations, CV, entretiens blancs", "Candidatures actives"),
]


def _e(text: str) -> str:
    return escape(str(text))


def render_week_cards(weeks: list[dict], *, prefix: str = "cs50p") -> str:
    parts = ['<div class="curriculum-grid">']
    for w in weeks:
        topics = ", ".join(_e(t) for t in w["topics"][:8])
        if len(w["topics"]) > 8:
            topics += "…"
        parts.append(f"""
<article class="curriculum-card" id="{prefix}-w{w['week']}">
  <div class="curriculum-head">
    <span class="curriculum-num">Semaine {w['week']}</span>
    <span class="curriculum-hours">{_e(w['hours'])}</span>
  </div>
  <h4><a href="{_e(w['url'])}" target="_blank" rel="noopener">{_e(w['title'])}</a></h4>
  <p class="curriculum-topics"><strong>Sujets :</strong> {topics}</p>
  <ul class="curriculum-skills">{''.join(f'<li>{_e(s)}</li>' for s in w['skills'])}</ul>
  <p class="curriculum-deliverable"><strong>Livrable :</strong> {_e(w['deliverable'])}</p>
</article>""")
    parts.append("</div>")
    return "\n".join(parts)


def render_table_rows(rows: list[tuple]) -> str:
    return "\n".join(
        "<tr>" + "".join(f"<td>{_e(c)}</td>" for c in row) + "</tr>"
        for row in rows
    )


def render_cs50p_section() -> str:
    return f"""
<section id="cs50p-detail">
  <h2><span class="num">A</span> CS50P — Programme semaine par semaine</h2>
  <p class="section-lead">
    Parcours officiel
    <a href="https://cs50.harvard.edu/python" target="_blank" rel="noopener">Introduction à la programmation avec Python (CS50P)</a>
    (David Malan, Harvard). Dix semaines, séries de problèmes notées, projet final.
    <strong>Durée totale :</strong> 90 à 140 heures.
  </p>
  {render_week_cards(CS50P_WEEKS)}
</section>"""


def render_fcc_section() -> str:
    mod_rows = render_table_rows(
        [(m[0], f"{FCC_BASE}/#{m[1]}", m[2], m[3]) for m in FCC_MODULES]
    )
    proj_rows = render_table_rows([(p[0], p[1], p[2]) for p in FCC_CERT_PROJECTS])
    legacy = ", ".join(_e(x) for x in FCC_LEGACY_PY4E)
    return f"""
<section id="fcc-detail">
  <h2><span class="num">B</span> freeCodeCamp — Calcul scientifique avec Python</h2>
  <p class="section-lead">
    Certification
    <a href="{FCC_BASE}/" target="_blank" rel="noopener">Calcul scientifique avec Python</a>
  (Scientific Computing with Python).
    Parcours par exercices interactifs et <strong>cinq projets obligatoires</strong> pour le certificat.
    Section historique <em>Python pour tous</em> (Charles Severance) disponible en complément.
  </p>
  <h3 class="subsection-title">Modules interactifs (parcours actuel)</h3>
  <div class="table-wrap"><table>
    <thead><tr><th>Module</th><th>Lien</th><th>Contenu</th><th>Durée</th></tr></thead>
    <tbody>{mod_rows}</tbody>
  </table></div>
  <h3 class="subsection-title">Cinq projets de certification (obligatoires)</h3>
  <div class="table-wrap"><table>
    <thead><tr><th>Projet</th><th>Description</th><th>Compétences évaluées</th></tr></thead>
    <tbody>{proj_rows}</tbody>
  </table></div>
  <div class="phase-banner">
    <strong>Parcours historique PY4E :</strong> {legacy}.
    Vidéos et exercices complémentaires en bas du parcours freeCodeCamp.
  </div>
</section>"""


def render_pbl_section() -> str:
    blocks = []
    for level, projects in PBL_CATALOG:
        items = "".join(
            f"<tr><td>{_e(name)}</td><td>{_e(skills)}</td></tr>"
            for name, skills in projects
        )
        blocks.append(f"""
<h3 class="subsection-title">{_e(level)}</h3>
<div class="table-wrap"><table>
  <thead><tr><th>Projet</th><th>Compétences visées</th></tr></thead>
  <tbody>{items}</tbody>
</table></div>""")
    return f"""
<section id="pbl-catalog">
  <h2><span class="num">C</span> Apprentissage par projets — Catalogue Python</h2>
  <p class="section-lead">
    Sélection structurée depuis
    <a href="https://github.com/practical-tutorials/project-based-learning" target="_blank" rel="noopener">Apprentissage par projets</a>
    (Project Based Learning).
    Chaque projet enrichit votre dossier de réalisations sur GitHub.
    Réalisez <strong>au moins trois projets</strong> avant de postuler.
  </p>
  {''.join(blocks)}
</section>"""


def render_byox_section() -> str:
    blocks = []
    for track, level, projects in BYOX_TRACKS:
        items = "".join(
            f"<tr><td>{_e(name)}</td><td>{_e(desc)}</td><td>{_e(dur)}</td></tr>"
            for name, desc, dur in projects
        )
        blocks.append(f"""
<h3 class="subsection-title">{_e(track)} <span class="badge level">{_e(level)}</span></h3>
<div class="table-wrap"><table>
  <thead><tr><th>Projet</th><th>Concepts clés</th><th>Durée estimée</th></tr></thead>
  <tbody>{items}</tbody>
</table></div>""")
    return f"""
<section id="byox-catalog">
  <h2><span class="num">D</span> Construisez votre propre X — Parcours de reconstruction</h2>
  <p class="section-lead">
    Catalogue
    <a href="https://github.com/codecrafters-io/build-your-own-x" target="_blank" rel="noopener">Construisez votre propre X</a>
    (Build Your Own X).
    Reconstruire des technologies connues pour comprendre leur fonctionnement interne.
    <strong>Objectif :</strong> un projet terminé sur douze mois.
  </p>
  {''.join(blocks)}
</section>"""


def render_git_detail_section() -> str:
    oh_rows = render_table_rows(GIT_OH_MY)
    lgb_rows = render_table_rows(GIT_LGB_LEVELS)
    return f"""
<section id="git-detail">
  <h2><span class="num">E</span> Git — Parcours complet (jeu et simulateur)</h2>
  <p class="section-lead">
    <strong>Ordre recommandé :</strong>
    <a href="https://ohmygit.org" target="_blank" rel="noopener">Oh My Git !</a> (intuition visuelle),
    puis <a href="https://learngitbranching.js.org" target="_blank" rel="noopener">Apprendre les branches Git</a>
    (Learn Git Branching — maîtrise technique).
    Ensuite : dépôt GitHub réel avec branches et demandes de fusion.
  </p>
  <h3 class="subsection-title">Oh My Git ! — niveaux</h3>
  <div class="table-wrap"><table>
    <thead><tr><th>Niveau</th><th>Objectif</th><th>Durée</th></tr></thead>
    <tbody>{oh_rows}</tbody>
  </table></div>
  <h3 class="subsection-title">Apprendre les branches Git — niveaux</h3>
  <div class="table-wrap"><table>
    <thead><tr><th>Identifiant</th><th>Nom</th><th>Compétences</th><th>Durée</th></tr></thead>
    <tbody>{lgb_rows}</tbody>
  </table></div>
</section>"""


def render_sd_detail_section() -> str:
    phase_blocks = []
    for title, topics in SD_PHASES:
        lis = "".join(f"<li>{_e(t)}</li>" for t in topics)
        phase_blocks.append(f"""
<div class="curriculum-phase">
  <h4>{_e(title)}</h4>
  <ul>{lis}</ul>
</div>""")
    case_rows = render_table_rows(SD_INTERVIEW_CASES)
    return f"""
<section id="sd-detail">
  <h2><span class="num">F</span> Conception de systèmes — Programme d'étude (12 semaines)</h2>
  <p class="section-lead">
    Basé sur le
    <a href="https://github.com/donnemartin/system-design-primer" target="_blank" rel="noopener">Guide de conception de systèmes</a>
    (System Design Primer).
    Six phases, fiches mémoire Anki, études de cas d'entretien avec solutions.
    À aborder <strong>après</strong> avoir déployé au moins une application avec base de données.
  </p>
  <div class="curriculum-phases">{''.join(phase_blocks)}</div>
  <h3 class="subsection-title">Cas d'entretien avec solutions</h3>
  <div class="table-wrap"><table>
    <thead><tr><th>Étude de cas</th><th>Concepts clés</th></tr></thead>
    <tbody>{case_rows}</tbody>
  </table></div>
</section>"""


def render_year_program_section() -> str:
    items = []
    for i, (month, theme, resources, goal) in enumerate(YEAR_PROGRAM, 1):
        items.append(f"""
<div class="timeline-item">
  <h4>Mois {i} — {_e(theme)}</h4>
  <p><strong>Ressources :</strong> {_e(resources)}</p>
  <ul><li>{_e(goal)}</li></ul>
</div>""")
    return f"""
<section id="programme-12-mois">
  <h2><span class="num">G</span> Programme ultra-complet — 12 mois</h2>
  <p class="section-lead">
    Parcours intégrant <strong>toutes les ressources</strong> du guide : CS50P, freeCodeCamp,
    apprentissage par projets, Construisez votre propre X, Git (Oh My Git ! et Apprendre les branches Git),
    guide de conception de systèmes.
    Rythme : <strong>12 à 15 heures par semaine</strong>. Ajustable selon votre disponibilité.
  </p>
  <div class="timeline">{''.join(items)}</div>
</section>"""


def render_all_curriculum_sections() -> str:
    return "\n".join([
        render_cs50p_section(),
        render_fcc_section(),
        render_pbl_section(),
        render_byox_section(),
        render_git_detail_section(),
        render_sd_detail_section(),
        render_year_program_section(),
    ])
