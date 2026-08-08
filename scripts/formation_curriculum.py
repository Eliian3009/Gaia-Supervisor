"""Données curriculaires — formation développeur ultra-complète (sources officielles)."""
from __future__ import annotations

from html import escape

# ── CS50P — semaines officielles (cs50.harvard.edu/python) ──────────────────

CS50P_WEEKS = [
    {
        "week": 0,
        "title": "Fonctions et variables",
        "url": "https://cs50.harvard.edu/python/weeks/0/",
        "topics": ["Fonctions", "Arguments", "Effets de bord", "Valeurs de retour", "Variables", "Commentaires", "Pseudo-code", "str", "int", "float", "def", "Portée", "return"],
        "skills": ["Écrire des fonctions réutilisables", "Lire des messages d'erreur", "Utiliser le mode interactif Python"],
        "deliverable": "Série de problèmes : fonctions simples, conversion de types, formatage de chaînes",
        "hours": "8–12 h",
    },
    {
        "week": 1,
        "title": "Conditions",
        "url": "https://cs50.harvard.edu/python/weeks/1/",
        "topics": ["if / elif / else", "Comparaisons", "Opérateurs logiques", "Booléens", "Indentation", "match (Python 3.10+)"],
        "skills": ["Modéliser des décisions", "Valider des entrées utilisateur"],
        "deliverable": "Problèmes : jeux de devinettes, calculs conditionnels, validation",
        "hours": "8–12 h",
    },
    {
        "week": 2,
        "title": "Boucles",
        "url": "https://cs50.harvard.edu/python/weeks/2/",
        "topics": ["while", "for", "range()", "listes", "dicts (introduction)", "break / continue"],
        "skills": ["Itérer sur des collections", "Éviter les boucles infinies"],
        "deliverable": "Problèmes : traitement de listes, génération de motifs, agrégations",
        "hours": "10–14 h",
    },
    {
        "week": 3,
        "title": "Exceptions",
        "url": "https://cs50.harvard.edu/python/weeks/3/",
        "topics": ["try / except / else / finally", "ValueError", "Gestion d'erreurs", "Validation robuste"],
        "skills": ["Programmer de façon défensive", "Messages d'erreur clairs"],
        "deliverable": "Problèmes : parseurs tolérants aux erreurs, menus interactifs",
        "hours": "8–12 h",
    },
    {
        "week": 4,
        "title": "Bibliothèques",
        "url": "https://cs50.harvard.edu/python/weeks/4/",
        "topics": ["import", "modules", "random", "statistics", "requests (intro)", "packages", "pip"],
        "skills": ["Réutiliser l'écosystème Python", "Lire la documentation officielle"],
        "deliverable": "Problèmes : scripts utilisant des bibliothèques standard et tierces",
        "hours": "10–14 h",
    },
    {
        "week": 5,
        "title": "Tests unitaires",
        "url": "https://cs50.harvard.edu/python/weeks/5/",
        "topics": ["pytest / unittest", "assert", "Tests de régression", "Couverture de cas limites"],
        "skills": ["Écrire des tests avant/après le code", "Déboguer via les tests"],
        "deliverable": "Problèmes : fonctions testées automatiquement",
        "hours": "10–14 h",
    },
    {
        "week": 6,
        "title": "Fichiers (E/S)",
        "url": "https://cs50.harvard.edu/python/weeks/6/",
        "topics": ["open()", "with", "CSV", "JSON", "Lecture/écriture", "Encodage UTF-8"],
        "skills": ["Persister des données", "Parser des formats structurés"],
        "deliverable": "Problèmes : analyse de fichiers CSV/JSON, génération de rapports",
        "hours": "10–14 h",
    },
    {
        "week": 7,
        "title": "Expressions régulières",
        "url": "https://cs50.harvard.edu/python/weeks/7/",
        "topics": ["re", "Motifs", "groupes", "re.search / re.findall", "Validation de formats"],
        "skills": ["Extraire des données de texte", "Nettoyer des entrées"],
        "deliverable": "Problèmes : validateurs e-mail, extraction de motifs",
        "hours": "8–12 h",
    },
    {
        "week": 8,
        "title": "Programmation orientée objet",
        "url": "https://cs50.harvard.edu/python/weeks/8/",
        "topics": ["class", "__init__", "self", "méthodes", "héritage", "propriétés", "dataclasses (intro)"],
        "skills": ["Modéliser des domaines métier", "Encapsuler l'état"],
        "deliverable": "Problèmes : classes métier (comptes, inventaires, jeux)",
        "hours": "12–16 h",
    },
    {
        "week": 9,
        "title": "Et cetera — synthèse",
        "url": "https://cs50.harvard.edu/python/weeks/9/",
        "topics": ["set", "dict avancés", "lambda", "map/filter", "list comprehensions", "Projet final"],
        "skills": ["Synthèse du parcours", "Projet autonome structuré"],
        "deliverable": "Projet final CS50P (application complète au choix)",
        "hours": "15–25 h",
    },
]

CS50_ECOSYSTEM = [
    ("CS50x", "https://cs50.harvard.edu/x", "C → Python → SQL → web", "12 sem.", "Fondations informatiques complètes"),
    ("CS50P", "https://cs50.harvard.edu/python", "Python pur", "9 sem.", "Objectif Python direct — recommandé"),
    ("CS50 Web", "https://cs50.harvard.edu/web", "HTML, CSS, JS, Django", "10 sem.", "Après CS50P ou CS50x"),
    ("CS50 SQL", "https://cs50.harvard.edu/sql", "Bases de données relationnelles", "7 sem.", "Complément data / backend"),
    ("CS50 AI", "https://cs50.harvard.edu/ai", "IA, ML, réseaux de neurones", "7 sem.", "Après bases solides"),
    ("CS50 Cybersecurity", "https://cs50.harvard.edu/cybersecurity", "Sécurité applicative", "5 sem.", "Profil sécurité / ops"),
]

# ── freeCodeCamp — Scientific Computing with Python ─────────────────────────

FCC_BASE = "https://www.freecodecamp.org/learn/scientific-computing-with-python"

FCC_MODULES = [
    ("Bases de Python", "introduction-to-python-basics", "Variables, types, opérateurs, entrées/sorties", "15–20 h"),
    ("Boucles et séquences", "learn-python-loops-and-sequences", "for, while, listes, tuples, chaînes", "20–25 h"),
    ("Dictionnaires et ensembles", "learn-python-dictionaries-and-sets", "dict, set, structures associatives", "15–20 h"),
    ("Gestion des erreurs", "learn-error-handling-in-python", "try/except, lever des exceptions", "10–15 h"),
    ("Classes et objets", "learn-python-classes-and-objects", "POO fondamentale, attributs, méthodes", "20–25 h"),
    ("POO avancée", "introduction-to-oop-in-python", "Héritage, polymorphisme, encapsulation", "15–20 h"),
    ("Structures de données linéaires", "introduction-to-linear-data-structures-in-python", "Piles, files, listes chaînées", "20–25 h"),
    ("Algorithmes", "learn-algorithms-in-python", "Tri, recherche, complexité", "25–30 h"),
    ("Graphes et arbres", "learn-graphs-and-trees-in-python", "Parcours, arbres binaires", "25–30 h"),
    ("Programmation dynamique", "learn-dynamic-programming-in-python", "Mémoïsation, sous-problèmes", "20–25 h"),
]

FCC_CERT_PROJECTS = [
    ("Arithmetic Formatter", "arithmetique", "Formater des opérations arithmétiques multi-lignes", "Fonctions, boucles, formatage"),
    ("Time Calculator", "temps", "Additionner des durées et calculer le jour de la semaine", "Dates, exceptions, logique"),
    ("Budget App", "budget", "Application de catégorisation de dépenses", "Classes, encapsulation, rapports"),
    ("Polygon Area Calculator", "geometrie", "Calculer aires et périmètres de polygones", "Héritage, formules mathématiques"),
    ("Probability Calculator", "probabilites", "Simuler des tirages et estimer des probabilités", "Classes, random, statistiques"),
]

FCC_LEGACY_PY4E = [
    "Pourquoi programmer ?", "Variables et expressions", "Exécution conditionnelle", "Fonctions",
    "Boucles et itérations", "Chaînes de caractères", "Fichiers", "Listes", "Dictionnaires",
    "Tuples", "Expressions régulières", "Programmation réseau", "Services web", "POO", "Bases de données", "Visualisation",
]

# ── Project Based Learning — catalogue Python ───────────────────────────────

PBL_CATALOG = [
    ("Débutant", [
        ("Calculatrice en ligne de commande", "CLI, fonctions, conditions"),
        ("Liste de tâches (Todo)", "Fichiers JSON, CRUD simple"),
        ("Jeu du pendu", "Chaînes, boucles, random"),
        ("Convertisseur d'unités", "Fonctions, validation d'entrée"),
        ("Générateur de mots de passe", "random, string, sécurité basique"),
    ]),
    ("Intermédiaire", [
        ("API REST avec Flask", "HTTP, JSON, routes, méthodes"),
        ("API REST avec FastAPI", "Typage, docs auto, async intro"),
        ("Extracteur web (web scraping)", "requests, BeautifulSoup, CSV"),
        ("Bot Discord", "API tierce, événements, async"),
        ("Tableau de bord météo", "API externe, cache, affichage"),
        ("Gestionnaire de contacts", "SQLite, CRUD, interface CLI ou web"),
    ]),
    ("Avancé", [
        ("Moteur de recherche miniature", "Indexation, ranking basique"),
        ("Système de recommandation", "Données, similarité, ML intro"),
        ("Plateforme de blogs", "Auth, base de données, templates"),
        ("Pipeline ETL données", "Extraction, transformation, chargement"),
        ("Chat en temps réel", "WebSockets, concurrence"),
    ]),
]

# ── Build Your Own X — parcours recommandé ──────────────────────────────────

BYOX_TRACKS = [
    ("Fondations système", "Intermédiaire", [
        ("Interpréteur de commandes (Shell)", "Processus, fork, parsing", "1–3 sem."),
        ("Git simplifié", "Objets Git, commits, branches", "2–4 sem."),
        ("SQLite / base de données", "Stockage, requêtes, persistance", "2–4 sem."),
    ]),
    ("Réseau et services", "Intermédiaire avancé", [
        ("Serveur HTTP", "Sockets, requêtes HTTP, routing", "1–2 sem."),
        ("Redis", "Structures en mémoire, protocole RESP", "2–3 sem."),
        ("Load balancer", "Répartition, health checks", "1–2 sem."),
    ]),
    ("Langages et compilation", "Avancé", [
        ("Interpréteur Lisp", "AST, évaluation, environnements", "3–6 sem."),
        ("Compilateur (subset)", "Lexer, parser, codegen", "4–8 sem."),
        ("Docker / conteneur", "Namespaces, images, isolation", "3–5 sem."),
    ]),
    ("Spécialisations", "Avancé", [
        ("Blockchain", "Chaîne de blocs, preuve de travail", "2–4 sem."),
        ("Moteur de recherche", "Crawl, index, ranking", "4–6 sem."),
        ("BitTorrent", "P2P, protocole, pièces", "3–5 sem."),
    ]),
]

# ── Git — parcours Oh My Git + Learn Git Branching ──────────────────────────

GIT_OH_MY = [
    ("Introduction", "Commits et historique visuel", "30 min"),
    ("Branches", "Créer et fusionner des branches", "45 min"),
    ("Remotes", "Notion de dépôt distant (intro)", "30 min"),
    ("États du working tree", "Staging, modifications", "45 min"),
    ("Boss final", "Synthèse des mécanismes Git", "30 min"),
]

GIT_LGB_LEVELS = [
    ("main", "Introduction", "Commits, branches, fusion basique", "30 min"),
    ("rampup1", "Montée en puissance 1", "Rebase intro, HEAD", "45 min"),
    ("rampup2", "Montée en puissance 2", "Détacher HEAD, références", "45 min"),
    ("merge1", "Fusion 1", "Merge, conflits simples", "1 h"),
    ("merge2", "Fusion 2", "Stratégies de fusion", "1 h"),
    ("merge3", "Fusion 3", "Conflits complexes", "1 h"),
    ("rebase", "Rebase", "Rebase interactif, historique propre", "1–2 h"),
    ("remote", "Dépôts distants", "push, pull, fetch", "1 h"),
    ("remoteAdvanced", "Remote avancé", "Tracking branches, pull requests", "1 h"),
]

# ── System Design Primer — programme d'étude ────────────────────────────────

SD_PHASES = [
    ("Phase 1 — Fondations (semaines 1–2)", [
        "Performance vs scalabilité", "Latence vs débit", "Disponibilité vs cohérence",
        "Théorème CAP", "Modèles de cohérence (faible, éventuelle, forte)",
    ]),
    ("Phase 2 — Infrastructure (semaines 3–4)", [
        "DNS", "CDN (push / pull)", "Répartiteur de charge (L4 / L7)",
        "Proxy inverse", "Montée en charge horizontale", "Modèles de disponibilité",
    ]),
    ("Phase 3 — Application (semaines 5–6)", [
        "Couche application", "Microservices", "Découverte de services",
        "Communication : TCP, UDP, RPC, REST", "Files de messages et files de tâches",
    ]),
    ("Phase 4 — Données (semaines 7–8)", [
        "SGBDR : réplication maître-esclave / maître-maître", "Fédération, partitionnement",
        "Dénormalisation, optimisation SQL", "NoSQL : clé-valeur, document, colonnes, graphe",
        "SQL ou NoSQL — critères de choix",
    ]),
    ("Phase 5 — Performance (semaines 9–10)", [
        "Stratégies de cache (cache-aside, write-through, write-behind)",
        "Cache client, CDN, serveur web, base de données, application",
        "Asynchronisme, contre-pression (back pressure)", "Sécurité applicative",
    ]),
    ("Phase 6 — Entretiens (semaines 11–12)", [
        "Méthode en 4 étapes (besoins, design haut niveau, composants, scale)",
        "Calculs enveloppe (latences, puissances de 2)", "Études de cas réelles",
        "Fiches mémoire Anki", "Questions d'entretien avec solutions",
    ]),
]

SD_INTERVIEW_CASES = [
    ("Raccourcisseur d'URL (Pastebin / Bit.ly)", "Hachage, base de données, redirection"),
    ("Fil d'actualité Twitter / Facebook", "Fan-out, cache, timeline"),
    ("Robot d'indexation web", "Crawl, file d'URL, déduplication"),
    ("Agrégateur financier (Mint)", "API tierces, synchronisation, sécurité"),
    ("Graphe social", "Graphes, recommandations, partitionnement"),
    ("Cache clé-valeur pour moteur de recherche", "Sharding, cohérence, éviction"),
    ("Classement des ventes Amazon", "Compteurs, agrégation, fenêtres temporelles"),
    ("Système à millions d'utilisateurs sur AWS", "Auto-scaling, multi-AZ, monitoring"),
]

# ── Programme 12 mois — 52 semaines ─────────────────────────────────────────

YEAR_PROGRAM = [
    ("Mois 1", "Python fondations", "CS50P semaines 0–2 + Oh My Git !", "Variables à boucles, premiers commits"),
    ("Mois 2", "Python structuré", "CS50P semaines 3–5 + FCC modules 1–3", "Exceptions, bibliothèques, tests"),
    ("Mois 3", "Python données", "CS50P semaines 6–8 + FCC modules 4–6", "Fichiers, regex, POO"),
    ("Mois 4", "Projet + Git pro", "CS50P semaine 9 + LGB + PBL projet 1", "Projet final CS50P, API REST"),
    ("Mois 5", "Algorithmes FCC", "FCC modules 7–10 + PBL projet 2", "Structures de données, algorithmes"),
    ("Mois 6", "Certification FCC", "5 projets certification FCC + portfolio", "Certificat freeCodeCamp"),
    ("Mois 7", "Web et déploiement", "CS50 Web (partie 1) + PBL projet 3", "HTML/CSS/JS, déploiement"),
    ("Mois 8", "Profondeur BYOX", "Build Your Own X — Shell ou Git", "Compréhension système"),
    ("Mois 9", "BYOX réseau", "Build Your Own X — HTTP ou Redis", "Services et protocoles"),
    ("Mois 10", "Conception — phases 1–3", "System Design Primer fondations + infra", "Scalabilité, CDN, load balancer"),
    ("Mois 11", "Conception — phases 4–6", "System Design Primer données + entretiens", "Bases, cache, cas d'usage"),
    ("Mois 12", "Synthèse emploi", "Portfolio, CV, entretiens blancs, BYOX optionnel", "Candidatures actives"),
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


def render_table_rows(rows: list[tuple], cols: int) -> str:
    out = []
    for row in rows:
        cells = "".join(f"<td>{_e(c)}</td>" for c in row)
        out.append(f"<tr>{cells}</tr>")
    return "\n".join(out)


def render_cs50p_section() -> str:
    return f"""
<section id="cs50p-detail">
  <h2><span class="num">A</span> CS50P — Programme semaine par semaine</h2>
  <p class="section-lead">
    Parcours officiel <a href="https://cs50.harvard.edu/python" target="_blank" rel="noopener">CS50's Introduction to Programming with Python</a>
    (David Malan, Harvard). Dix semaines, séries de problèmes notées, projet final.
    <strong>Durée totale :</strong> 90 à 140 heures.
  </p>
  {render_week_cards(CS50P_WEEKS)}
</section>"""


def render_fcc_section() -> str:
    mod_rows = render_table_rows(
        [(m[0], f"{FCC_BASE}/#{m[1]}", m[2], m[3]) for m in FCC_MODULES], 4
    )
    proj_rows = render_table_rows(
        [(p[0], p[2], p[3]) for p in FCC_CERT_PROJECTS], 3
    )
    legacy = ", ".join(_e(x) for x in FCC_LEGACY_PY4E)
    return f"""
<section id="fcc-detail">
  <h2><span class="num">B</span> freeCodeCamp — Calcul scientifique avec Python</h2>
  <p class="section-lead">
    Certification <a href="{FCC_BASE}/" target="_blank" rel="noopener">Scientific Computing with Python</a>.
    Parcours moderne par exercices interactifs + <strong>5 projets obligatoires</strong> pour le certificat.
    Section legacy <em>Python for Everybody</em> (Charles Severance) disponible en complément.
  </p>
  <h3 class="subsection-title">Modules interactifs (parcours actuel)</h3>
  <div class="table-wrap"><table>
    <thead><tr><th>Module</th><th>Lien</th><th>Contenu</th><th>Durée</th></tr></thead>
    <tbody>{mod_rows}</tbody>
  </table></div>
  <h3 class="subsection-title">5 projets de certification (obligatoires)</h3>
  <div class="table-wrap"><table>
    <thead><tr><th>Projet</th><th>Description</th><th>Compétences évaluées</th></tr></thead>
    <tbody>{proj_rows}</tbody>
  </table></div>
  <div class="phase-banner">
    <strong>Legacy PY4E :</strong> {legacy}.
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
  <h2><span class="num">C</span> Project Based Learning — Catalogue Python</h2>
  <p class="section-lead">
    Sélection structurée depuis
    <a href="https://github.com/practical-tutorials/project-based-learning" target="_blank" rel="noopener">practical-tutorials/project-based-learning</a>.
    Chaque projet renforce le portfolio GitHub. Réalisez <strong>3 projets minimum</strong> avant de postuler.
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
  <h2><span class="num">D</span> Build Your Own X — Parcours de reconstruction</h2>
  <p class="section-lead">
    Catalogue
    <a href="https://github.com/codecrafters-io/build-your-own-x" target="_blank" rel="noopener">codecrafters-io/build-your-own-x</a>.
    Reconstruire des technologies connues pour comprendre leur fonctionnement interne.
    <strong>Objectif :</strong> 1 projet BYOX terminé sur 12 mois.
  </p>
  {''.join(blocks)}
</section>"""


def render_git_detail_section() -> str:
    oh_rows = render_table_rows([(l[0], l[1], l[2]) for l in GIT_OH_MY], 3)
    lgb_rows = render_table_rows([(l[0], l[1], l[2], l[3]) for l in GIT_LGB_LEVELS], 4)
    return f"""
<section id="git-detail">
  <h2><span class="num">E</span> Git — Parcours complet (jeu + simulateur)</h2>
  <p class="section-lead">
    <strong>Ordre obligatoire :</strong>
    <a href="https://ohmygit.org" target="_blank" rel="noopener">Oh My Git !</a> (intuition visuelle)
    puis <a href="https://learngitbranching.js.org" target="_blank" rel="noopener">Learn Git Branching</a> (maîtrise technique).
    Ensuite : dépôt GitHub réel avec branches et demandes de fusion.
  </p>
  <h3 class="subsection-title">Oh My Git ! — niveaux</h3>
  <div class="table-wrap"><table>
    <thead><tr><th>Niveau</th><th>Objectif</th><th>Durée</th></tr></thead>
    <tbody>{oh_rows}</tbody>
  </table></div>
  <h3 class="subsection-title">Learn Git Branching — niveaux</h3>
  <div class="table-wrap"><table>
    <thead><tr><th>ID</th><th>Nom</th><th>Compétences</th><th>Durée</th></tr></thead>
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
    case_rows = render_table_rows([(c[0], c[1]) for c in SD_INTERVIEW_CASES], 2)
    return f"""
<section id="sd-detail">
  <h2><span class="num">F</span> Conception de systèmes — Programme d'étude (12 semaines)</h2>
  <p class="section-lead">
    Basé sur le
    <a href="https://github.com/donnemartin/system-design-primer" target="_blank" rel="noopener">System Design Primer</a>
    (donnemartin). Six phases, fiches mémoire Anki, études de cas d'entretien avec solutions.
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
  Project Based Learning, Build Your Own X, Git (Oh My Git + LGB), System Design Primer.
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
