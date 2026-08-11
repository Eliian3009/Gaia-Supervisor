#!/usr/bin/env python3
"""Génère 5 présentations PDF alternatives — interface unifiée Gaia-Opal v3.0.0-opal.

Fusionne mode simple (7 agents) + mode expert (24 modules, 5 groupes sidebar)
en un seul mode d'utilisation simple, épuré et lisible.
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
VERSION = "v3.0.0-opal"
ACCENT = "#f09040"  # Orange Rouille — thème Wasteland (ui/themes.py)

# ── Contexte v3.0.0-opal (README main) ─────────────────────────────────

ZONES = [
    ("✨", "Ga-ia", "Chat, modèle, auto, savoir (tiroir 🧠)"),
    ("🎨", "Création", "Images, rêves, 3D, voix, vision 3D"),
    ("📶", "Connexion", "Wi-Fi, Mesh RJ45, iPhone, OAuth QR"),
    ("📅", "Quotidien", "Agenda, courriel, fichiers, plugins"),
    ("⚙", "Paramètres", "settings_hub V232, sync, sécurité, avancé"),
]

# Mode simple actuel (README v3) — 7 agents
AGENTS_SIMPLE = ["Ga-ia", "Savoir", "Création", "Quotidien", "Vision", "Système", "Ops"]
# Groupes mode expert actuel — 5 groupes sidebar
EXPERT_GROUPS = [
    "💬 Parler & Créer",
    "📅 Quotidien",
    "🏠 Environnement",
    "🚀 Agent & Ops",
    "🔧 Technique",
]
# Agents absorbés en interne dans le mode unifié proposé
AGENTS_INTERNAL = ["Savoir", "Vision", "Système", "Ops"]

# 24 apps registre v3 (apps/registry.py @ main)
APPS_V3 = (
    "cube chat autopilot skills plugins codegraph deploy sense world fleet "
    "files knowledge terminal agenda network mail studio3d unreal dreams "
    "imagegen health system github vision voice home"
).split()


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


def _agent_fusion() -> str:
    chips = []
    for z in ("Ga-ia", "Création", "Connexion", "Quotidien", "Paramètres"):
        chips.append(f'<span class="agent-chip visible">{_esc(z)}</span>')
    for a in AGENTS_INTERNAL:
        chips.append(f'<span class="agent-chip hidden">{_esc(a)} (interne)</span>')
    return f'<div class="agent-fusion">{"".join(chips)}</div>'


def _context_slide() -> str:
    groups = " · ".join(EXPERT_GROUPS)
    return f"""
<div class="page slide">
  <div class="slide-eyebrow">Contexte · {VERSION}</div>
  <h2>Deux modes → un seul mode</h2>
  <p class="slide-lead">Gaia-Opal <strong>{VERSION}</strong> propose aujourd'hui <strong>deux interfaces</strong> : mode <strong>simple</strong> (chat + combo 7 agents + tiroirs 🧠📷) et mode <strong>expert</strong> ({len(APPS_V3)} modules en 5 groupes sidebar). Thème <strong>Orange Rouille</strong> (Wasteland). Objectif des 5 concepts : <strong>une seule interface</strong>, sans bascule visible, accès ergonomique aux {len(APPS_V3)} modules + nouveautés Mesh/mobile.</p>
  <div class="compare-grid">
    <div class="compare-box before">
      <h4>Avant — {VERSION} actuel</h4>
      Combo 7 agents ({", ".join(AGENTS_SIMPLE[:4])}…) · expert : {groups} · toggle Simple/Expert · Trust=0
    </div>
    <div class="compare-box after">
      <h4>Après — mode unifié proposé</h4>
      5 zones · agents internes invisibles · settings_hub V232 · modules en 1–2 clics · chat toujours dispo
    </div>
  </div>
  <div class="map-compact">
    {''.join(f'<div class="map-chip"><strong>{_esc(e)}</strong>{_esc(n)}</div>' for e, n, _ in ZONES)}
  </div>
  <p class="slide-lead" style="margin-top:0.5rem">Nouveautés v3 intégrées : Mesh RJ45 (V224), sync iPhone (V227), OAuth QR (V228), vocal offline (V231), vision 3D (V230), audit sécurité (V235).</p>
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

WF_CHAT_FIRST = f"""
<div class="wf-unified wf-chat-only">
  <div class="wf-top">✨ Ga-ia · nemotron-nano · auto · Orange Rouille</div>
  <div class="wf-main">
    <div class="bubble b-user">Scan le réseau Mesh et montre mon agenda</div>
    <div class="bubble b-thought">→ Connexion (V224) + Quotidien (agenda V225)</div>
    <div class="bubble b-agent">3 nœuds Mesh détectés. 2 événements aujourd'hui.</div>
    <div class="wf-preview" style="min-height:50px">📅 aperçu agenda</div>
  </div>
  <div class="wf-bottom">
    <span class="wf-pill on">✨ Ga-ia</span>
    <span class="wf-pill">🎨</span><span class="wf-pill">📶</span>
    <span class="wf-pill">📅</span><span class="wf-pill">⚙</span>
  </div>
</div>"""

WF_HUB_TILES = f"""
<div class="wf-unified">
  <div class="wf-top">Gaia-Opal {VERSION} · Accueil Wasteland</div>
  <div class="wf-body" style="flex-direction:column;padding:8px">
    <div class="wf-tiles" style="grid-template-columns:repeat(5,1fr)">
      <div class="wf-tile"><strong>✨</strong>Ga-ia</div>
      <div class="wf-tile" style="border-color:{ACCENT}"><strong>🎨</strong>Création</div>
      <div class="wf-tile"><strong>📶</strong>Connexion</div>
      <div class="wf-tile"><strong>📅</strong>Quotidien</div>
      <div class="wf-tile"><strong>⚙</strong>Param.</div>
    </div>
    <div style="margin-top:6px;font-size:0.5rem;color:#d4a882">🎨 Création — modules v3 :</div>
    <div class="wf-tiles">
      <div class="wf-tile"><strong>🖼</strong>Images</div>
      <div class="wf-tile"><strong>💭</strong>Rêves</div>
      <div class="wf-tile"><strong>🧊</strong>3D</div>
      <div class="wf-tile"><strong>🔊</strong>Voix</div>
      <div class="wf-tile"><strong>👁</strong>Vision 3D</div>
      <div class="wf-tile"><strong>🧰</strong>Plugins</div>
    </div>
  </div>
</div>"""

WF_RAIL_CONTEXT = f"""
<div class="wf-unified">
  <div class="wf-top">📶 Connexion · Mesh RJ45 10.0.0.x</div>
  <div class="wf-body">
    <div class="wf-rail">
      <div class="ico">✨</div><div class="ico">🎨</div><div class="ico on">📶</div>
      <div class="ico">📅</div><div class="ico">⚙</div>
    </div>
    <div class="wf-main">
      <div class="wf-search">🔍 « scan wifi », « sync iphone », « oauth google »…</div>
      <div class="wf-tiles" style="grid-template-columns:repeat(4,1fr)">
        <div class="wf-tile" style="border-color:{ACCENT}"><strong>🌐</strong>Réseau</div>
        <div class="wf-tile"><strong>📡</strong>Mesh</div>
        <div class="wf-tile"><strong>📱</strong>iPhone</div>
        <div class="wf-tile"><strong>🔐</strong>OAuth QR</div>
      </div>
    </div>
  </div>
</div>"""

WF_TABS_SEARCH = f"""
<div class="wf-unified">
  <div class="wf-search" style="margin:6px;border-radius:6px">⌘K — « terminal », « plugins », « audit sécurité »…</div>
  <div class="wf-tabs">
    <div class="wf-tab">✨ Ga-ia</div>
    <div class="wf-tab">🎨 Création</div>
    <div class="wf-tab">📶</div>
    <div class="wf-tab on">📅</div>
    <div class="wf-tab">⚙</div>
  </div>
  <div class="wf-main">
    <div class="wf-chips">
      <span class="chip" style="border-color:{ACCENT};color:{ACCENT}">📋 Agenda</span>
      <span class="chip">✉ Courriel</span><span class="chip">📁 Fichiers</span>
      <span class="chip">🧠 Savoir</span><span class="chip">🧰 Plugins</span>
    </div>
    <div class="wf-preview" style="margin-top:6px;min-height:90px">Panneau Agenda · sync V225</div>
  </div>
</div>"""

WF_SCROLL_SECTIONS = f"""
<div class="wf-unified">
  <div class="wf-top">Gaia-Opal · Vue unique · {VERSION}</div>
  <div class="wf-scroll">
    <div class="wf-section"><h5>📅 Aujourd'hui</h5><div class="wf-chips">
      <span class="chip">Agenda</span><span class="chip">Courriel</span><span class="chip">Fichiers</span>
    </div></div>
    <div class="wf-section" style="border-color:{ACCENT}"><h5>🎨 Créer</h5><div class="wf-chips">
      <span class="chip">Images</span><span class="chip">Voix V231</span><span class="chip">Vision 3D</span>
    </div></div>
    <div class="wf-section"><h5>📶 Connecter</h5><div class="wf-chips">
      <span class="chip">Mesh V224</span><span class="chip">iPhone V227</span><span class="chip">Wi-Fi V223</span>
    </div></div>
    <div class="wf-section"><h5>⚙ Paramètres (settings_hub V232)</h5><div class="wf-chips">
      <span class="chip">Sync</span><span class="chip">Sécurité V235</span><span class="chip">Terminal</span>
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
            "NL : « scan wifi », « montre mon agenda » → core/nl_intents.py",
            "Pastille 🎨 → imagegen, dreams, studio3d, voice, vision_3d",
            "Paramètres › Avancé : terminal, deploy, fleet, autopilot (Trust=0)",
        ],
        agent_strategy="Les 7 agents simple (README v3) fusionnent en 5 zones : Savoir→tiroir Ga-ia, Vision→Création, Système→Connexion, Ops→Paramètres›Avancé",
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
            f"{len(APPS_V3)} modules répartis sous 5 zones (+ Avancé repliable)",
            "Tuiles icône + libellé · thème Orange Rouille homogène",
            "Favoris épinglables (agenda, chat, images…)",
        ],
        agent_strategy="Les 5 groupes expert (Parler&Créer, Quotidien, Environnement, Ops, Technique) se replient en 5 tuiles d'accueil.",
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
            "Rail gauche 52 px : 5 icônes (texture Wasteland)",
            "Bandeau : titre zone + recherche NL + fil d'Ariane",
            "Centre : module actif (GAIA_SIMPLE_UI=1 par défaut)",
            "Inspecteur droit repliable — comme expert v3 actuel",
        ],
        modules_access=[
            "Zone Connexion : network, mesh V224, mobile_sync V227, oauth_qr V228",
            "Recherche : accès direct aux 24 apps",
            "Accents cuivre par zone (ui/agent_tokens.py · Orange Rouille)",
        ],
        agent_strategy="Rail = 5 zones. Proche sidebar expert v3 mais réduite à 5 entrées au lieu de 5 groupes × N modules.",
        pros=[
            "Navigation rapide entre zones",
            "Équilibre densité / lisibilité",
            "Proche de l'architecture expert v3 (sidebar + centre + inspecteur)",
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
            "⌘K : « plugins », « audit sécurité », « sync iphone » → saut direct",
            "Chips : modules du groupe expert correspondant",
            "Paramètres = settings_hub V232 (comptes, Mesh, 2FA, UI)",
        ],
        agent_strategy="Onglet = zone. Routage NL (nl_intents.py) + detect_agent() en arrière-plan. Savoir via tiroir 🧠 ou recherche.",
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
            "« Aujourd'hui » : agenda, mail, fichiers (80 % usage familial)",
            "« Avancé » replié : terminal, deploy, fleet, codegraph, unreal",
            "settings_hub V232 accessible depuis section Paramètres",
        ],
        agent_strategy="Sections = fusion des 5 groupes expert + 7 agents. Routage 100 % interne. Compagnon vivant (11 ambiances) sur section Ga-ia.",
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
  <span class="cover-pill">Gaia-Opal {VERSION} · Orange Rouille · {_esc(c.best_for)}</span>
  <div class="cover-foot">
    <span>5 zones · {len(APPS_V3)} modules · agents internes</span>
    <span>{VERSION} · août 2026</span>
  </div>
</div>"""


def _concept_detail(c: Concept) -> list[str]:
    nav = _bullets(c.navigation)
    mod = _bullets(c.modules_access)
    pc = _pros_cons(c.pros, c.cons)
    agents = _agent_fusion()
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
  <h2 style="margin-top:0.6rem">Accès aux modules ({len(APPS_V3)} apps v3)</h2>
  {mod}
</div>""",
        f"""
<div class="page slide">
  <div class="slide-eyebrow">Concept {c.num} — Agents</div>
  <h2>Fusion simple (7) + expert (5 groupes)</h2>
  <p class="slide-lead">{_esc(c.agent_strategy)}</p>
  {agents}
  <table class="nav-matrix">
    <tr><th>Zone UI</th><th>Absorbe (v3)</th><th>Modules exemples</th></tr>
    <tr><td>✨ Ga-ia</td><td>agent auto + savoir</td><td>chat, cube, knowledge, autonomy V236</td></tr>
    <tr><td>🎨 Création</td><td>agent création + vision</td><td>imagegen, voice V231, vision_3d V230, studio3d</td></tr>
    <tr><td>📶 Connexion</td><td>agent système + réseau</td><td>network, mesh V224, wifi V223, mobile V227</td></tr>
    <tr><td>📅 Quotidien</td><td>agent quotidien</td><td>agenda, mail, files, plugins, sync V225</td></tr>
    <tr><td>⚙ Paramètres</td><td>agent ops + settings_hub</td><td>settings_hub V232, health, security V235, terminal</td></tr>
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
  <h2 style="margin-top:0.75rem">Recommandation hybride (alignée {VERSION})</h2>
  <p class="slide-lead">Combiner <strong>Rail contextuel</strong> (concept 3) — structure proche expert v3 — + <strong>Chat d'abord</strong> (concept 1) comme écran Ga-ia par défaut + <strong>Recherche ⌘K</strong> (concept 4). S'appuyer sur <code>settings_hub</code> V232 déjà présent pour la zone Paramètres. Un seul mode visible — plus de toggle Simple/Expert.</p>
  {_bullets([
      "Supprimer combo 7 agents et bascule Simple/Expert de l'en-tête",
      "5 zones = seule taxonomie · thème Orange Rouille conservé",
      "Agents Savoir, Vision, Système, Ops : routage interne (specialist_agents)",
      "Groupe Technique expert → Paramètres › Avancé (repliable)",
      "Mesh/mobile/OAuth intégrés dans zone Connexion (V223–V228)",
      "Trust=0 conservé · confirm_token pour mail/réseau/deploy",
  ])}
  <div class="slide-end">
    <strong>Prochaine étape : choisir un concept ou l'hybride</strong>
    <span>github.com/Eliian3009/Gaia-Supervisor · docs/presentation/alternatives-unifiees/</span>
  </div>
</div>"""


def _master_cover() -> str:
    return """
<div class="page slide-cover">
  <span class="aud-badge">{VERSION} · Présentations UI · 5 alternatives</span>
  <h1>Gaia-Opal — Interface unifiée</h1>
  <p class="cover-sub">Cinq propositions pour fusionner le <strong>mode simple</strong> (7 agents) et le <strong>mode expert</strong> ({len(APPS_V3)} modules) en un seul parcours : simple, épuré, Orange Rouille. Intègre Mesh RJ45, sync mobile, settings_hub et audit sécurité v3.</p>
  <div class="map-compact" style="margin-top:1.5rem">
    <div class="map-chip"><strong>1</strong>Chat d'abord</div>
    <div class="map-chip"><strong>2</strong>Hubs tuiles</div>
    <div class="map-chip"><strong>3</strong>Rail contextuel</div>
    <div class="map-chip"><strong>4</strong>Onglets + ⌘K</div>
    <div class="map-chip"><strong>5</strong>Flux unique</div>
  </div>
  <span class="cover-pill">Document de conception · {VERSION} · pas d'implémentation code</span>
  <div class="cover-foot">
    <span>5 zones · {len(APPS_V3)} modules · Trust=0 · offline-first</span>
    <span>{VERSION} · août 2026</span>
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


def build_viewer_html() -> str:
    """Page navigateur avec liens HTML (GitHub ne prévisualise pas les PDF)."""
    branch = "cursor/ui-unifiee-pdf-56e3"
    base_raw = (
        f"https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/{branch}"
        f"/docs/presentation/alternatives-unifiees"
    )
    preview = "https://htmlpreview.github.io/?"

    def link(file: str, label: str, desc: str = "") -> str:
        url = preview + base_raw + "/" + file
        d = f'<p class="link-desc">{_esc(desc)}</p>' if desc else ""
        return (
            f'<a class="link-card" href="{_esc(url)}" target="_blank" rel="noopener">'
            f"<strong>{_esc(label)}</strong>{d}</a>"
        )

    concept_links = "".join(
        link(
            f"concept-{c.num:02d}-{c.slug}.html",
            f"{c.num}. {c.title}",
            c.tagline,
        )
        for c in CONCEPTS
    )
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Gaia-Opal {VERSION} — 5 interfaces unifiées</title>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;600;700&display=swap');
    :root {{
      --bg: #0e0805; --panel: #181008; --line: #6b4428;
      --accent: #f09040; --ink: #faf0e4; --muted: #d4a882;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Source Sans 3', system-ui, sans-serif;
      background: var(--bg); color: var(--ink);
      line-height: 1.55; padding: 2rem 1.5rem; max-width: 52rem; margin: 0 auto;
    }}
    h1 {{ color: var(--accent); font-size: 1.75rem; margin-bottom: 0.35rem; }}
    .sub {{ color: var(--muted); margin-bottom: 1.5rem; }}
    .badge {{
      display: inline-block; font-size: 0.7rem; font-weight: 700;
      text-transform: uppercase; letter-spacing: 0.1em;
      padding: 0.25rem 0.65rem; border-radius: 999px;
      border: 1px solid var(--accent); color: var(--accent);
      margin-bottom: 0.75rem;
    }}
    .links {{ display: flex; flex-direction: column; gap: 0.55rem; }}
    .link-card {{
      display: block; padding: 0.85rem 1rem;
      background: var(--panel); border: 1px solid var(--line);
      border-radius: 8px; color: var(--ink); text-decoration: none;
      transition: border-color 0.15s;
    }}
    .link-card:hover {{ border-color: var(--accent); }}
    .link-card strong {{ color: var(--accent); display: block; margin-bottom: 0.2rem; }}
    .link-desc {{ font-size: 0.88rem; color: var(--muted); }}
    .tip {{
      margin-top: 1.5rem; padding: 0.75rem 1rem;
      border-left: 3px solid var(--accent);
      background: rgba(240,144,64,0.08); font-size: 0.85rem; color: var(--muted);
    }}
    code {{ color: var(--accent); font-size: 0.85em; }}
  </style>
</head>
<body>
  <span class="badge">{VERSION} · Orange Rouille</span>
  <h1>5 interfaces unifiées Gaia-Opal</h1>
  <p class="sub">Fusion mode simple (7 agents) + mode expert (24 modules). Cliquez pour ouvrir chaque concept dans le navigateur — <strong>les PDF GitHub ne s'affichent pas</strong>, utilisez ces liens HTML.</p>
  <div class="links">
    {link("index.html", "★ Synthèse comparative", "Comparaison des 5 concepts + recommandation hybride")}
    {concept_links}
  </div>
  <div class="tip">
    <strong>Sur votre PC :</strong> ouvrez <code>docs\\presentation\\alternatives-unifiees\\voir.html</code> ou lancez
    <code>scripts\\Build-UI-Unifiee-Presentations.bat</code> puis double-cliquez les fichiers <code>.html</code>.
    PDF locaux : <code>docs\\presentation\\exports\\Gaia-Opal-UI-Concept-*.pdf</code>
  </div>
</body>
</html>"""


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    index_path = OUT_DIR / "index.html"
    index_path.write_text(build_index_html(), encoding="utf-8")
    print(f"OK: {index_path.relative_to(ROOT)}")
    viewer_path = OUT_DIR / "voir.html"
    viewer_path.write_text(build_viewer_html(), encoding="utf-8")
    print(f"OK: {viewer_path.relative_to(ROOT)}")
    for c in CONCEPTS:
        path = OUT_DIR / f"concept-{c.num:02d}-{c.slug}.html"
        path.write_text(build_concept_html(c), encoding="utf-8")
        pages = path.read_text(encoding="utf-8").count('class="page')
        print(f"OK: {path.name} (~{pages} pages)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
