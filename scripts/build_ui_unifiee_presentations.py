#!/usr/bin/env python3
"""Génère 5 présentations PDF alternatives — interface unifiée Gaia-Opal.

Fusionne les deux équipes d'agents (7 agents legacy + 5 onglets UI) en un seul
mode d'utilisation simple, épuré et lisible.
"""
from __future__ import annotations

import html
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from presentation_theme import css_pdf_unifiee_bundle  # noqa: E402

PRES = ROOT / "docs" / "presentation"
OUT_DIR = PRES / "alternatives-unifiees"

# ── Contexte partagé ────────────────────────────────────────────────────

ZONES = [
    ("✨", "Ga-ia", "Chat, modèle, mode auto"),
    ("🎨", "Création", "Images, vidéo, musique, 3D, voix"),
    ("📶", "Connexion", "Wi-Fi, Bluetooth, USB"),
    ("📅", "Quotidien", "Agenda, courriel, notes, contacts"),
    ("⚙", "Paramètres", "Sync comptes, métadonnées, avancé"),
]

AGENTS_VISIBLE = ["Ga-ia", "Création", "Connexion", "Quotidien", "Paramètres"]
AGENTS_HIDDEN = ["Savoir", "Vision", "Système", "Ops"]


def _esc(s: str) -> str:
    return html.escape(s, quote=True)


def _bullets(items: list[str]) -> str:
    return "<ul class='bullet-list'>" + "".join(f"<li>{_esc(i)}</li>" for i in items) + "</ul>"


def _pros_cons(pros: list[str], cons: list[str]) -> str:
    pl = "".join(f"<li>{_esc(p)}</li>" for p in pros)
    cl = "".join(f"<li>{_esc(c)}</li>" for c in cons)
    return f"""
<div class="pros-cons">
  <div class="pros"><strong>Avantages</strong><ul>{pl}</ul></div>
  <div class="cons"><strong>Limites</strong><ul>{cl}</ul></div>
</div>"""


def _agent_fusion(visible: list[str], hidden: list[str]) -> str:
    chips = []
    for a in visible:
        chips.append(f'<span class="agent-chip visible">{_esc(a)}</span>')
    for a in hidden:
        chips.append(f'<span class="agent-chip hidden">{_esc(a)} (interne)</span>')
    return f'<div class="agent-fusion">{"".join(chips)}</div>'


def _context_slide() -> str:
    return f"""
<div class="page slide">
  <div class="slide-eyebrow">Contexte</div>
  <h2>Deux équipes → un seul mode</h2>
  <p class="slide-lead">Aujourd'hui Gaia-Opal mélange <strong>7 agents legacy</strong> (Savoir, Vision, Système, Ops…) et <strong>5 onglets UI</strong> (Ga-ia, Création, Connexion, Quotidien, Paramètres), plus un basculement simple/expert. L'objectif : <strong>une seule interface</strong>, sans jargon, accès ergonomique aux ~30 modules.</p>
  <div class="compare-grid">
    <div class="compare-box before">
      <h4>Avant — double logique</h4>
      Combo 7 agents · sidebar expert 8 groupes · mode novice vs expert · routage opaque
    </div>
    <div class="compare-box after">
      <h4>Après — mode unique</h4>
      5 zones utilisateur · agents internes invisibles · modules accessibles en 1–2 clics · chat toujours disponible
    </div>
  </div>
  <div class="map-compact">
    {''.join(f'<div class="map-chip"><strong>{_esc(e)}</strong>{_esc(n)}</div>' for e, n, _ in ZONES)}
  </div>
  <p class="slide-lead" style="margin-top:0.5rem">Les 5 concepts suivants proposent des dispositions différentes pour atteindre ce but.</p>
</div>"""


@dataclass(frozen=True)
class Concept:
    num: int
    slug: str
    title: str
    tagline: str
    philosophy: str
    wireframe: str
    navigation: list[str]
    modules_access: list[str]
    agent_strategy: str
    pros: list[str]
    cons: list[str]
    best_for: str


# ── Wireframes ────────────────────────────────────────────────────────────

WF_CHAT_FIRST = """
<div class="wf-unified wf-chat-only">
  <div class="wf-top">✨ Ga-ia · modèle local · auto</div>
  <div class="wf-main">
    <div class="bubble b-user">Génère une image de coucher de soleil</div>
    <div class="bubble b-thought">→ agent Création · module Images</div>
    <div class="bubble b-agent">Voici votre image. Voulez-vous la retravailler ?</div>
    <div class="wf-preview" style="min-height:50px">🖼 aperçu</div>
  </div>
  <div class="wf-bottom">
    <span class="wf-pill on">✨ Ga-ia</span>
    <span class="wf-pill">🎨</span><span class="wf-pill">📶</span>
    <span class="wf-pill">📅</span><span class="wf-pill">⚙</span>
  </div>
</div>"""

WF_HUB_TILES = """
<div class="wf-unified">
  <div class="wf-top">Gaia-Opal · Accueil</div>
  <div class="wf-body" style="flex-direction:column;padding:8px">
    <div class="wf-tiles" style="grid-template-columns:repeat(5,1fr)">
      <div class="wf-tile"><strong>✨</strong>Ga-ia</div>
      <div class="wf-tile" style="border-color:#5eead4"><strong>🎨</strong>Création</div>
      <div class="wf-tile"><strong>📶</strong>Connexion</div>
      <div class="wf-tile"><strong>📅</strong>Quotidien</div>
      <div class="wf-tile"><strong>⚙</strong>Param.</div>
    </div>
    <div style="margin-top:6px;font-size:0.5rem;color:#8896a8">🎨 Création — choisir un module :</div>
    <div class="wf-tiles">
      <div class="wf-tile"><strong>🖼</strong>Images</div>
      <div class="wf-tile"><strong>💭</strong>Rêves</div>
      <div class="wf-tile"><strong>🧊</strong>3D</div>
      <div class="wf-tile"><strong>🔊</strong>Voix</div>
      <div class="wf-tile"><strong>🎬</strong>Vidéo</div>
      <div class="wf-tile"><strong>🎵</strong>Musique</div>
    </div>
  </div>
</div>"""

WF_RAIL_CONTEXT = """
<div class="wf-unified">
  <div class="wf-top">📅 Quotidien · Calendrier</div>
  <div class="wf-body">
    <div class="wf-rail">
      <div class="ico">✨</div><div class="ico">🎨</div><div class="ico">📶</div>
      <div class="ico on">📅</div><div class="ico">⚙</div>
    </div>
    <div class="wf-main">
      <div class="wf-search">🔍 Rechercher un module ou une action…</div>
      <div class="wf-tiles" style="grid-template-columns:repeat(4,1fr)">
        <div class="wf-tile"><strong>📅</strong>Agenda</div>
        <div class="wf-tile" style="border-color:#5eead4"><strong>✉</strong>Courriel</div>
        <div class="wf-tile"><strong>📝</strong>Notes</div>
        <div class="wf-tile"><strong>👤</strong>Contacts</div>
      </div>
    </div>
  </div>
</div>"""

WF_TABS_SEARCH = """
<div class="wf-unified">
  <div class="wf-search" style="margin:6px;border-radius:6px">⌘K — « ouvrir terminal », « sync google »…</div>
  <div class="wf-tabs">
    <div class="wf-tab">✨ Ga-ia</div>
    <div class="wf-tab on">🎨 Création</div>
    <div class="wf-tab">📶</div>
    <div class="wf-tab">📅</div>
    <div class="wf-tab">⚙</div>
  </div>
  <div class="wf-main">
    <div class="wf-chips">
      <span class="chip" style="border-color:#5eead4;color:#5eead4">🖼 Images</span>
      <span class="chip">💭 Rêves</span><span class="chip">🧊 3D</span>
      <span class="chip">🔊 Voix</span><span class="chip">🎬 Vidéo</span>
    </div>
    <div class="wf-preview" style="margin-top:6px;min-height:90px">Panneau Images actif</div>
  </div>
</div>"""

WF_SCROLL_SECTIONS = """
<div class="wf-unified">
  <div class="wf-top">Gaia-Opal · Vue unique</div>
  <div class="wf-scroll">
    <div class="wf-section"><h5>📅 Aujourd'hui</h5><div class="wf-chips">
      <span class="chip">Agenda</span><span class="chip">Courriel</span><span class="chip">Notes</span>
    </div></div>
    <div class="wf-section" style="border-color:#5eead4"><h5>🎨 Créer</h5><div class="wf-chips">
      <span class="chip">Images</span><span class="chip">Vidéo</span><span class="chip">Musique</span>
    </div></div>
    <div class="wf-section"><h5>📶 Connecter</h5><div class="wf-chips">
      <span class="chip">Wi-Fi</span><span class="chip">Bluetooth</span><span class="chip">USB</span>
    </div></div>
    <div class="wf-section"><h5>⚙ Paramètres &amp; avancé</h5><div class="wf-chips">
      <span class="chip">Sync</span><span class="chip">Terminal</span><span class="chip">Deploy</span>
    </div></div>
  </div>
</div>"""

CONCEPTS: tuple[Concept, ...] = (
    Concept(
        num=1,
        slug="chat-first",
        title="Chat d'abord",
        tagline="Une fenêtre, une conversation — tout le reste en second plan",
        philosophy="L'utilisateur ne choisit jamais d'agent. Ga-ia route en silence vers Création, Connexion, Quotidien ou Paramètres. Les 5 pastilles en bas servent de raccourcis directs vers les hubs.",
        wireframe=WF_CHAT_FIRST,
        navigation=[
            "Écran unique : fil de chat + zone média contextuelle",
            "Barre basse : 5 pastilles (zones), jamais 7 agents",
            "Clic pastille → ouvre le hub sans quitter le chat",
            "Pas de sidebar, pas de mode expert visible",
        ],
        modules_access=[
            "Langage naturel : « envoie un mail à Marie » → Quotidien",
            "Pastille 🎨 → grille Création (6 modules)",
            "Paramètres > Avancé pour Ops (terminal, deploy…)",
        ],
        agent_strategy="5 agents visibles fusionnent les 7 legacy : Savoir→Ga-ia+Paramètres, Vision→Création, Système→Connexion, Ops→Paramètres>Avancé",
        pros=[
            "Courbe d'apprentissage minimale",
            "Cohérent avec « compagnon vivant »",
            "Aucune charge cognitive (pas de combo agent)",
        ],
        cons=[
            "Utilisateurs power moins de contrôle direct",
            "Modules techniques peu visibles",
        ],
        best_for="Famille, télétravail, usage quotidien conversationnel",
    ),
    Concept(
        num=2,
        slug="hub-tuiles",
        title="Hubs en tuiles",
        tagline="5 portes d'entrée — chaque zone déploie ses modules",
        philosophy="L'accueil affiche 5 grandes tuiles égales. Un clic ouvre une sous-grille filtrée. Navigation en deux niveaux maximum : Zone → Module.",
        wireframe=WF_HUB_TILES,
        navigation=[
            "Écran d'accueil : 5 tuiles pleine largeur",
            "Clic tuile → grille des modules de la zone",
            "Fil d'Ariane : Accueil › Création › Images",
            "Bouton « Parler à Ga-ia » flottant en bas à droite",
        ],
        modules_access=[
            "30 modules répartis sous 5 hubs (+ sous-menu Avancé)",
            "Tuiles avec icône + libellé court (pas de jargon)",
            "Favoris épinglables sur l'accueil (max 6)",
        ],
        agent_strategy="Agents = étiquettes internes de routage ; l'UI n'affiche que les 5 hubs. Savoir/Vision/Ops absorbés dans les hubs correspondants.",
        pros=[
            "Très lisible visuellement",
            "Découverte naturelle des modules",
            "Pas de texte à taper pour naviguer",
        ],
        cons=[
            "Deux clics minimum pour un module profond",
            "Écran d'accueil peut sembler chargé avec favoris",
        ],
        best_for="Tablette, écran tactile, utilisateurs visuels",
    ),
    Concept(
        num=3,
        slug="rail-contextuel",
        title="Rail contextuel",
        tagline="5 icônes à gauche — contenu et raccourcis à droite",
        philosophy="Inspiré des apps modernes (mail, musique). Rail fixe de 5 zones. Le centre affiche le hub ou module actif. Recherche globale en haut.",
        wireframe=WF_RAIL_CONTEXT,
        navigation=[
            "Rail gauche 52 px : 5 icônes verticales",
            "Bandeau : titre zone + recherche + fil d'Ariane",
            "Centre : hub actif ou module ouvert",
            "Inspecteur droit repliable (état, créations) — optionnel",
        ],
        modules_access=[
            "Hub affiche 4–8 tuiles de modules",
            "Recherche : accès direct à n'importe quel module",
            "Raccents couleur par zone (tokens agent_tokens.py)",
        ],
        agent_strategy="Rail = 5 agents UI. Agents cachés activés par contexte (ex. Vision quand module Caméra ouvert).",
        pros=[
            "Navigation rapide entre zones",
            "Équilibre densité / lisibilité",
            "Proche de l'implémentation actuelle (PR #23)",
        ],
        cons=[
            "Rail peut être étroit sur petits écrans",
            "Inspecteur droit = complexité si toujours visible",
        ],
        best_for="Desktop quotidien, utilisateurs intermédiaires",
    ),
    Concept(
        num=4,
        slug="onglets-recherche",
        title="Onglets + recherche",
        tagline="5 onglets en haut — palette universelle pour tout atteindre",
        philosophy="Onglets horizontaux classiques. La recherche ⌘K est le raccourci principal pour power users. Les onglets structurent, la recherche accélère.",
        wireframe=WF_TABS_SEARCH,
        navigation=[
            "Barre recherche persistante (haut)",
            "5 onglets : Ga-ia · Création · Connexion · Quotidien · Paramètres",
            "Sous chaque onglet : chips modules + panneau actif",
            "Historique récent sous la recherche",
        ],
        modules_access=[
            "⌘K : « terminal », « calendrier », « wifi » → saut direct",
            "Chips cliquables sous l'onglet actif",
            "Paramètres regroupe sync + section Avancé (Ops)",
        ],
        agent_strategy="Onglet = agent visible. detect_agent() reste actif pour le chat. Savoir accessible via recherche « mémoire » ou hub Ga-ia.",
        pros=[
            "Familier (navigateur, IDE)",
            "Recherche compense la profondeur",
            "Bonne scalabilité (nouveaux modules)",
        ],
        cons=[
            "Onglets + chips = deux niveaux visuels",
            "Recherche nécessaire pour modules rares",
        ],
        best_for="Power users légers, développeurs occasionnels",
    ),
    Concept(
        num=5,
        slug="flux-unique",
        title="Flux unique",
        tagline="Un seul défilement — sections repliables par intention",
        philosophy="Fini les modes et sidebars. Une colonne centrale avec sections : Aujourd'hui, Créer, Connecter, Savoir, Avancé. Scroll = carte mentale de l'app.",
        wireframe=WF_SCROLL_SECTIONS,
        navigation=[
            "Colonne unique scrollable",
            "Sections repliables (accordéon)",
            "Section ouverte = grille modules + chat intégré",
            "En-tête fixe : logo + recherche + profil sync",
        ],
        modules_access=[
            "« Aujourd'hui » : agenda, mail, notes (80 % usage)",
            "« Avancé » replié par défaut : terminal, deploy, fleet",
            "Glisser-déposer pour réordonner les sections (option)",
        ],
        agent_strategy="Sections = regroupement fonctionnel, pas d'agents nommés. Routage 100 % interne. Fusion totale des 2 équipes.",
        pros=[
            "Vue d'ensemble immédiate",
            "Pas de navigation latérale",
            "Sections repliables = épuré par défaut",
        ],
        cons=[
            "Scroll long si tout déplié",
            "Moins adapté aux workflows multi-fenêtres",
        ],
        best_for="Usage familial, premier contact, démo produit",
    ),
)


def _cover(c: Concept) -> str:
    return f"""
<div class="page slide-cover">
  <span class="concept-num">0{c.num}</span>
  <span class="concept-badge">Concept {c.num} / 5</span>
  <h1>{_esc(c.title)}</h1>
  <p class="cover-sub">{_esc(c.tagline)}</p>
  <p class="cover-sub" style="font-size:0.88rem;margin-top:0.5rem">{_esc(c.philosophy)}</p>
  <span class="cover-pill">Gaia-Opal · Interface unifiée · {_esc(c.best_for)}</span>
  <div class="cover-foot">
    <span>5 zones · agents internes invisibles · ~30 modules</span>
    <span>v1.4 · août 2026</span>
  </div>
</div>"""


def _concept_detail(c: Concept) -> list[str]:
    nav = _bullets(c.navigation)
    mod = _bullets(c.modules_access)
    pc = _pros_cons(c.pros, c.cons)
    agents = _agent_fusion(AGENTS_VISIBLE, AGENTS_HIDDEN)
    return [
        f"""
<div class="page slide">
  <div class="slide-eyebrow">Concept {c.num} — Disposition</div>
  <h2>{_esc(c.title)} : wireframe</h2>
  <p class="slide-lead">{_esc(c.philosophy)}</p>
  {c.wireframe}
  <div class="slide-phrase">Idéal pour : {_esc(c.best_for)}</div>
</div>""",
        f"""
<div class="page slide">
  <div class="slide-eyebrow">Concept {c.num} — Navigation</div>
  <h2>Comment on se déplace</h2>
  {nav}
  <h2 style="margin-top:0.6rem">Accès aux modules</h2>
  {mod}
</div>""",
        f"""
<div class="page slide">
  <div class="slide-eyebrow">Concept {c.num} — Agents</div>
  <h2>Fusion des deux équipes</h2>
  <p class="slide-lead">{_esc(c.agent_strategy)}</p>
  {agents}
  <table class="nav-matrix">
    <tr><th>Zone UI</th><th>Agents absorbés</th><th>Exemples modules</th></tr>
    <tr><td>✨ Ga-ia</td><td>auto, savoir (partiel)</td><td>chat, knowledge, files</td></tr>
    <tr><td>🎨 Création</td><td>creative, vision (média)</td><td>images, voix, 3D, caméra</td></tr>
    <tr><td>📶 Connexion</td><td>system (réseau)</td><td>wifi, bluetooth, USB</td></tr>
    <tr><td>📅 Quotidien</td><td>life</td><td>agenda, mail, notes, contacts</td></tr>
    <tr><td>⚙ Paramètres</td><td>settings, ops, system</td><td>sync, terminal, deploy</td></tr>
  </table>
  {pc}
</div>""",
    ]


def _synthesis() -> str:
    rows = "".join(
        f"<tr><td><strong>{c.num}. {_esc(c.title)}</strong></td>"
        f"<td>{_esc(c.tagline[:50])}…</td>"
        f"<td>{_esc(c.best_for)}</td></tr>"
        for c in CONCEPTS
    )
    return f"""
<div class="page slide">
  <div class="slide-eyebrow">Synthèse</div>
  <h2>Comparaison des 5 concepts</h2>
  <table class="nav-matrix">
    <tr><th>#</th><th>Approche</th><th>Public cible</th></tr>
    {rows}
  </table>
  <h2 style="margin-top:0.75rem">Recommandation hybride</h2>
  <p class="slide-lead">Combiner <strong>Rail contextuel</strong> (concept 3) comme structure desktop + <strong>Chat d'abord</strong> (concept 1) comme écran par défaut Ga-ia + <strong>Recherche ⌘K</strong> (concept 4) pour l'accès rapide. Un seul binaire, un seul mode — plus de bascule simple/expert visible.</p>
  {_bullets([
      "Supprimer le combo 7 agents et le toggle novice/expert de l'UI",
      "Garder 5 zones comme seule taxonomie utilisateur",
      "Agents Savoir, Vision, Système, Ops : routage interne uniquement",
      "Modules Ops regroupés sous Paramètres › Avancé (repliable)",
      "Chat Ga-ia accessible depuis n'importe quelle zone (bouton flottant ou onglet 1)",
  ])}
  <div class="slide-end">
    <strong>Prochaine étape : choisir un concept ou l'hybride</strong>
    <span>github.com/Eliian3009/Gaia-Supervisor · docs/presentation/alternatives-unifiees/</span>
  </div>
</div>"""


def _master_cover() -> str:
    return """
<div class="page slide-cover">
  <span class="aud-badge">Présentations UI · 5 alternatives</span>
  <h1>Gaia-Opal — Interface unifiée</h1>
  <p class="cover-sub">Cinq propositions pour fusionner les deux équipes d'agents en un seul mode d'utilisation : simple, épuré, lisible. Accès ergonomique aux modules sans jargon technique.</p>
  <div class="map-compact" style="margin-top:1.5rem">
    <div class="map-chip"><strong>1</strong>Chat d'abord</div>
    <div class="map-chip"><strong>2</strong>Hubs tuiles</div>
    <div class="map-chip"><strong>3</strong>Rail contextuel</div>
    <div class="map-chip"><strong>4</strong>Onglets + ⌘K</div>
    <div class="map-chip"><strong>5</strong>Flux unique</div>
  </div>
  <span class="cover-pill">Document de conception · pas d'implémentation code</span>
  <div class="cover-foot">
    <span>5 zones · ~30 modules · agents internes</span>
    <span>août 2026</span>
  </div>
</div>"""


def build_concept_html(c: Concept) -> str:
    parts = [_cover(c), _context_slide(), *_concept_detail(c)]
    css = css_pdf_unifiee_bundle()
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8"/>
  <title>Gaia-Opal — Concept {c.num} : {html.escape(c.title)}</title>
  <style>{css}</style>
</head>
<body>
{''.join(parts)}
</body>
</html>"""


def build_index_html() -> str:
    cards = "".join(
        f"""<div class="point-card">
          <div class="pc-icon">{c.num}</div>
          <strong>{_esc(c.title)}</strong>
          <span>{_esc(c.tagline)}</span>
        </div>"""
        for c in CONCEPTS
    )
    css = css_pdf_unifiee_bundle()
    body = f"""
{_master_cover()}
{_context_slide()}
<div class="page slide">
  <div class="slide-eyebrow">Sommaire</div>
  <h2>Les 5 concepts</h2>
  <div class="grid-4">{cards}</div>
  <p class="slide-lead" style="margin-top:0.75rem">Chaque concept dispose de son propre PDF (~5 pages) : wireframe, navigation, fusion agents, avantages/limites.</p>
</div>
{_synthesis()}
"""
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8"/>
  <title>Gaia-Opal — 5 alternatives interface unifiée</title>
  <style>{css}</style>
</head>
<body>
{body}
</body>
</html>"""


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    index_path = OUT_DIR / "index.html"
    index_path.write_text(build_index_html(), encoding="utf-8")
    print(f"OK: {index_path.relative_to(ROOT)}")
    for c in CONCEPTS:
        path = OUT_DIR / f"concept-{c.num:02d}-{c.slug}.html"
        path.write_text(build_concept_html(c), encoding="utf-8")
        pages = path.read_text(encoding="utf-8").count('class="page')
        print(f"OK: {path.name} (~{pages} pages)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
