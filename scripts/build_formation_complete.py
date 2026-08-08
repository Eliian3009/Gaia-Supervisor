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
  <a href="#fcc-detail">FCC</a>
  <a href="#pbl-catalog">PBL</a>
  <a href="#byox-catalog">BYOX</a>
  <a href="#git-detail">Git détaillé</a>
  <a href="#sd-detail">Systèmes</a>
  <a href="#programme-12-mois">12 mois</a>"""

TOC_EXTRA = """
      <li><a href="#cs50p-detail">Annexe A — CS50P semaine par semaine</a></li>
      <li><a href="#fcc-detail">Annexe B — freeCodeCamp (modules + certification)</a></li>
      <li><a href="#pbl-catalog">Annexe C — Catalogue Project Based Learning</a></li>
      <li><a href="#byox-catalog">Annexe D — Parcours Build Your Own X</a></li>
      <li><a href="#git-detail">Annexe E — Git complet (Oh My Git + LGB)</a></li>
      <li><a href="#sd-detail">Annexe F — Conception de systèmes (12 semaines)</a></li>
      <li><a href="#programme-12-mois">Annexe G — Programme ultra-complet 12 mois</a></li>"""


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

    HTML.write_text(text, encoding="utf-8")
    print(f"OK — curriculum injecté dans {HTML.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
