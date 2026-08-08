#!/usr/bin/env python3
"""Injecte le curriculum ultra-complet dans parcours-developpeur-complet.html."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "docs" / "formation" / "parcours-developpeur-complet.html"

MARKER_START = "<!-- FORMATION-CURRICULUM:START -->"
MARKER_END = "<!-- FORMATION-CURRICULUM:END -->"

EXTRA_CSS = """
    /* ── Curriculum ultra-complet ── */
    .curriculum-grid {
      display: grid;
      gap: 1rem;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      margin: 1.25rem 0 1.75rem;
    }
    .curriculum-card {
      background: var(--panel2);
      border: 1px solid var(--line);
      border-radius: var(--radius-lg);
      padding: 1.1rem 1.2rem;
    }
    .curriculum-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: .55rem;
      gap: .5rem;
    }
    .curriculum-num {
      font-size: .72rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: .06em;
      color: var(--accent);
    }
    .curriculum-hours {
      font-size: .72rem;
      color: var(--muted);
    }
    .curriculum-card h4 {
      margin: 0 0 .5rem;
      font-size: 1rem;
      line-height: 1.35;
    }
    .curriculum-card h4 a {
      color: var(--ink);
      text-decoration: none;
    }
    .curriculum-card h4 a:hover { color: var(--accent); }
    .curriculum-topics,
    .curriculum-deliverable {
      font-size: .86rem;
      color: var(--muted);
      margin: .45rem 0;
      line-height: 1.5;
    }
    .curriculum-skills {
      margin: .5rem 0;
      padding-left: 1.15rem;
      font-size: .86rem;
      color: var(--muted);
    }
    .curriculum-skills li { margin: .2rem 0; }
    .curriculum-phases {
      display: grid;
      gap: .85rem;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      margin: 1rem 0 1.5rem;
    }
    .curriculum-phase {
      background: var(--panel2);
      border: 1px solid var(--line);
      border-left: 3px solid var(--accent);
      border-radius: var(--radius);
      padding: .9rem 1rem;
    }
    .curriculum-phase h4 {
      margin: 0 0 .45rem;
      font-size: .9rem;
      color: var(--accent);
    }
    .curriculum-phase ul {
      margin: 0;
      padding-left: 1.1rem;
      font-size: .86rem;
      color: var(--muted);
    }
    .curriculum-phase li { margin: .22rem 0; }
"""

NAV_EXTRA = """
  <a href="#cs50p-detail">CS50P</a>
  <a href="#fcc-detail">freeCodeCamp</a>
  <a href="#pbl-catalog">Projets</a>
  <a href="#byox-catalog">Reconstruction</a>
  <a href="#git-detail">Git détaillé</a>
  <a href="#sd-detail">Systèmes</a>
  <a href="#programme-12-mois">12 mois</a>"""

TOC_EXTRA = """
      <li><a href="#cs50p-detail">Annexe A — CS50P semaine par semaine</a></li>
      <li><a href="#fcc-detail">Annexe B — freeCodeCamp (modules et certification)</a></li>
      <li><a href="#pbl-catalog">Annexe C — Catalogue d'apprentissage par projets</a></li>
      <li><a href="#byox-catalog">Annexe D — Parcours « Construisez votre propre X »</a></li>
      <li><a href="#git-detail">Annexe E — Git complet (Oh My Git ! et simulateur)</a></li>
      <li><a href="#sd-detail">Annexe F — Conception de systèmes (12 semaines)</a></li>
      <li><a href="#programme-12-mois">Annexe G — Programme ultra-complet sur 12 mois</a></li>"""

# Remplacements sur les sections statiques (hors bloc généré)
STATIC_FR_PATCHES: list[tuple[str, str]] = [
    (
        "Parcours <em>Scientific Computing with Python</em> (environ 300 heures).",
        "Parcours <em>Calcul scientifique avec Python</em> (environ 300 heures).",
    ),
    (
        "Constituer un portfolio et une certification",
        "Constituer un dossier de réalisations et une certification",
    ),
    (
        "un catalogue de tutoriels par projet (<em>Project Based Learning</em>) ou la reconstruction de technologies\n      depuis les fondations (<em>Build Your Own X</em>).",
        "un catalogue de tutoriels par projet (<em>Apprentissage par projets</em>) ou la reconstruction de technologies\n      depuis les fondations (<em>Construisez votre propre X</em>).",
    ),
    ("<h3>📚 Project Based Learning</h3>", "<h3>📚 Apprentissage par projets</h3>"),
    ("<h3>🔧 Build Your Own X</h3>", "<h3>🔧 Construisez votre propre X</h3>"),
    ("<th>Project Based Learning</th>", "<th>Apprentissage par projets</th>"),
    ("<th>Build Your Own X</th>", "<th>Construisez votre propre X</th>"),
    ("<td>Project Based Learning</td>", "<td>Apprentissage par projets</td>"),
    ("<td>Build Your Own X</td>", "<td>Construisez votre propre X</td>"),
    ("Portfolio GitHub", "Dossier de réalisations GitHub"),
    ("<h3>🎮 Oh My Git!</h3>", "<h3>🎮 Oh My Git !</h3>"),
    ("<th>Oh My Git!</th>", "<th>Oh My Git !</th>"),
    ("<h3>🌳 Learn Git Branching</h3>", "<h3>🌳 Apprendre les branches Git</h3>"),
    ("<th>Learn Git Branching</th>", "<th>Apprendre les branches Git</th>"),
    (
        "Simulateur interactif : fusion, rebase, cherry-pick, réinitialisation.",
        "Simulateur interactif : fusion, rebase, sélection de commits (cherry-pick), réinitialisation.",
    ),
    ("<h3>🏗 System Design Primer</h3>", "<h3>🏗 Guide de conception de systèmes</h3>"),
    ("Tableau détaillé — System Design Primer", "Tableau détaillé — Guide de conception de systèmes"),
    ("<td>IA, ML, réseaux de neurones</td>", "<td>IA, apprentissage automatique, réseaux de neurones</td>"),
    ("<td>Python pur (syntaxe, libs, projets)</td>", "<td>Python pur (syntaxe, bibliothèques, projets)</td>"),
    ("<td>Reconnaissance CV</td>", "<td>Reconnaissance sur le CV</td>"),
    ("<h4>Mois 2 — Python avancé + Git intro</h4>", "<h4>Mois 2 — Python avancé et introduction à Git</h4>"),
    ("<h4>Mois 3 — Git pro + 1er vrai projet</h4>", "<h4>Mois 3 — Git avancé et premier vrai projet</h4>"),
    ("Learn Git Branching · Project Based Learning (1 projet)", "Apprendre les branches Git · apprentissage par projets (1 projet)"),
    ("Projet pour le portfolio", "Projet pour le dossier de réalisations"),
    ("Projets pour le portfolio", "Projets pour le dossier de réalisations"),
    ("Project Based Learning · documentation", "Apprentissage par projets · documentation"),
    ("Build Your Own X (1 sujet au choix)", "Construisez votre propre X (1 sujet au choix)"),
    ("Documenter l'architecture dans le README", "Documenter l'architecture dans le fichier README"),
    ("System Design Primer · révision", "Guide de conception de systèmes · révision"),
    ("<td>Project Based Learning</td><td>✅", "<td>Apprentissage par projets</td><td>✅"),
    ("<td>Build Your Own X</td><td>✅", "<td>Construisez votre propre X</td><td>✅"),
    ("<td>Learn Git Branching</td><td>✅", "<td>Apprendre les branches Git</td><td>✅"),
    ("<td>System Design Primer</td><td>✅", "<td>Guide de conception de systèmes</td><td>✅"),
    (
        "* Build Your Own X : lecture gratuite · challenges Codecrafters optionnels payants.",
        "* Construisez votre propre X : lecture gratuite · défis Codecrafters optionnels payants.",
    ),
    ("trois projets Project Based Learning", "trois projets d'apprentissage par projets"),
    ("CS50 Web ou Build Your Own X", "CS50 Web ou Construisez votre propre X"),
    ("System Design Primer", "Guide de conception de systèmes"),
    ("entretiens blancs et Build Your Own X", "entretiens blancs et Construisez votre propre X"),
    ("projet Project Based Learning orienté", "projet d'apprentissage par projets orienté"),
    (
        "Vous êtes prêt à présenter un portfolio solide",
        "Vous êtes prêt à présenter un dossier de réalisations solide",
    ),
    ("Learn Git Branching (niveau avancé)", "Apprendre les branches Git (niveau avancé)"),
    ("Au moins une demande de fusion (pull request)", "Au moins une demande de fusion"),
    ("Un projet Build Your Own X commencé", "Un projet « Construisez votre propre X » commencé"),
    ("Dix fiches mémoire du System Design Primer assimilées", "Dix fiches mémoire du guide de conception de systèmes assimilées"),
    ("<strong>Learn Git Branching</strong>", "<strong>Apprendre les branches Git</strong>"),
    ("Oh My Git ! et Learn Git Branching", "Oh My Git ! et Apprendre les branches Git"),
    ("<td>Learn Git Branching</td>", "<td>Apprendre les branches Git</td>"),
    ("Oh My Git ! puis Learn Git Branching", "Oh My Git ! puis Apprendre les branches Git"),
    (
        "Ressources : CS50 · freeCodeCamp · Project Based Learning · Build Your Own X · Learn Git Branching · Oh My Git ! · Guide de conception de systèmes",
        "Ressources : CS50 · freeCodeCamp · Apprentissage par projets · Construisez votre propre X · Apprendre les branches Git · Oh My Git ! · Guide de conception de systèmes",
    ),
]


def apply_static_french(text: str) -> str:
    for old, new in STATIC_FR_PATCHES:
        text = text.replace(old, new)
    return text


def main() -> int:
    sys.path.insert(0, str(ROOT / "scripts"))
    from formation_curriculum import render_all_curriculum_sections  # noqa: E402

    if not HTML.is_file():
        print(f"Fichier introuvable : {HTML}", file=sys.stderr)
        return 1

    text = HTML.read_text(encoding="utf-8")
    curriculum = render_all_curriculum_sections()
    block = f"{MARKER_START}\n{curriculum}\n{MARKER_END}"

    # CSS
    if EXTRA_CSS.strip() not in text:
        text = text.replace("  </style>", f"{EXTRA_CSS}  </style>", 1)

    # Curriculum block
    pattern = re.compile(
        re.escape(MARKER_START) + r"[\s\S]*?" + re.escape(MARKER_END),
        re.MULTILINE,
    )
    if pattern.search(text):
        text = pattern.sub(block, text, count=1)
    else:
        anchor = '  <section id="checklist">'
        if anchor not in text:
            print("Ancre checklist introuvable", file=sys.stderr)
            return 1
        text = text.replace(anchor, f"{block}\n\n{anchor}", 1)

    # Navigation
    if 'href="#cs50p-detail"' not in text:
        text = text.replace(
            '  <a href="#checklist">Suivi</a>\n</nav>',
            f'  <a href="#checklist">Suivi</a>{NAV_EXTRA}\n</nav>',
        )

    # Sommaire
    if 'href="#cs50p-detail"' not in text.split("</ol>", 1)[0]:
        text = text.replace(
            '      <li><a href="#checklist">Liste de contrôle de progression</a></li>\n    </ol>',
            f'      <li><a href="#checklist">Liste de contrôle de progression</a></li>{TOC_EXTRA}\n    </ol>',
        )

    # Hero stats
    text = re.sub(
        r"<div class=\"stat\"><strong>8</strong><span>Modules thématiques</span></div>",
        '<div class="stat"><strong>15</strong><span>Modules et annexes</span></div>',
        text,
        count=1,
    )
    text = re.sub(
        r"<div class=\"stat\"><strong>6 à 12</strong><span>Mois \(rythme modéré\)</span></div>",
        '<div class="stat"><strong>6 à 12</strong><span>Mois (programme complet)</span></div>',
        text,
        count=1,
    )

    # Meta description
    text = text.replace(
        "Tableaux comparatifs, planning sur six mois et liste de contrôle.",
        "Curricula détaillés CS50P, freeCodeCamp, projets, Git, conception de systèmes — programme 12 mois.",
    )

    # Hero lead
    old_lead = (
        "tableaux comparatifs et planning semaine par semaine. Toutes les ressources citées sont gratuites"
    )
    new_lead = (
        "curricula détaillés issus des programmes officiels, catalogues de projets et planning sur 12 mois. "
        "Toutes les ressources citées sont gratuites"
    )
    text = text.replace(old_lead, new_lead, 1)

    text = apply_static_french(text)

    HTML.write_text(text, encoding="utf-8")
    print(f"OK — curriculum injecté dans {HTML.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
