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

from presentation_theme import css_pdf_unifiee_bundle, css_unifiee_screen_bundle  # noqa: E402

PRES = ROOT / "docs" / "presentation"
OUT_DIR = PRES / "alternatives-unifiees"
VERSION = "v5.0.0-opal"
ACCENT = "#f09040"  # Orange Rouille — thème Wasteland (ui/themes.py)

# ── Contexte v5.0.0-opal (README main + roadmap V300-V500) ──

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

# 401 modules totaux (v100-v500) — registry_v300.py
# v201-v245 (45) + v246-v300 (55 transition) + v301-v400 (100) + v401-v500 (100 transition) + v100-v200 (41 legacy)
APPS_V5 = (
    "cube chat autopilot skills plugins codegraph deploy sense world fleet "
    "files knowledge terminal agenda network mail studio3d unreal dreams "
    "imagegen health system github vision voice home "
    # v201-v245
    "multi_llm_orchestrator wifi_force_recovery sync_agenda notifications "
    "mobile_sync oauth_qr backup_mobile vision_3d voice_assistant settings_hub "
    "secure_scan ble_scan usb_programmer dashboard_families family_report "
    "security_suite product_finalize registry_v300 release_v300 "
    # v246-v300 (transition)
    "module_v246 module_v247 module_v248 module_v249 module_v250 "
    "module_v251 module_v252 module_v253 module_v254 module_v255 "
    "module_v256 module_v257 module_v258 module_v259 module_v260 "
    "module_v261 module_v262 module_v263 module_v264 module_v265 "
    "module_v266 module_v267 module_v268 module_v269 module_v270 "
    "module_v271 module_v272 module_v273 module_v274 module_v275 "
    "module_v276 module_v277 module_v278 module_v279 module_v280 "
    "module_v281 module_v282 module_v283 module_v284 module_v285 "
    "module_v286 module_v287 module_v288 module_v289 module_v290 "
    "module_v291 module_v292 module_v293 module_v294 module_v295 "
    "module_v296 module_v297 module_v298 module_v299 module_v300 "
    # v301-v400 (DevOps)
    "module_v301 module_v302 module_v303 module_v304 module_v305 "
    "module_v306 module_v307 module_v308 module_v309 module_v310 "
    "module_v311 module_v312 module_v313 module_v314 module_v315 "
    "module_v316 module_v317 module_v318 module_v319 module_v320 "
    "module_v321 module_v322 module_v323 module_v324 module_v325 "
    "module_v326 module_v327 module_v328 module_v329 module_v330 "
    "module_v331 module_v332 module_v333 module_v334 module_v335 "
    "module_v336 module_v337 module_v338 module_v339 module_v340 "
    "module_v341 module_v342 module_v343 module_v344 module_v345 "
    "module_v346 module_v347 module_v348 module_v349 module_v350 "
    "module_v351 module_v352 module_v353 module_v354 module_v355 "
    "module_v356 module_v357 module_v358 module_v359 module_v360 "
    "module_v361 module_v362 module_v363 module_v364 module_v365 "
    "module_v366 module_v367 module_v368 module_v369 module_v370 "
    "module_v371 module_v372 module_v373 module_v374 module_v375 "
    "module_v376 module_v377 module_v378 module_v379 module_v380 "
    "module_v381 module_v382 module_v383 module_v384 module_v385 "
    "module_v386 module_v387 module_v388 module_v389 module_v390 "
    "module_v391 module_v392 module_v393 module_v394 module_v395 "
    "module_v396 module_v397 module_v398 module_v399 module_v400 "
    # v401-v500 (Compliance)
    "module_v401 module_v402 module_v403 module_v404 module_v405 "
    "module_v406 module_v407 module_v408 module_v409 module_v410 "
    "module_v411 module_v412 module_v413 module_v414 module_v415 "
    "module_v416 module_v417 module_v418 module_v419 module_v420 "
    "module_v421 module_v422 module_v423 module_v424 module_v425 "
    "module_v426 module_v427 module_v428 module_v429 module_v430 "
    "module_v431 module_v432 module_v433 module_v434 module_v435 "
    "module_v436 module_v437 module_v438 module_v439 module_v440 "
    "module_v441 module_v442 module_v443 module_v444 module_v445 "
    "module_v446 module_v447 module_v448 module_v449 module_v450 "
    "module_v451 module_v452 module_v453 module_v454 module_v455 "
    "module_v456 module_v457 module_v458 module_v459 module_v460 "
    "module_v461 module_v462 module_v463 module_v464 module_v465 "
    "module_v466 module_v467 module_v468 module_v469 module_v470 "
    "module_v471 module_v472 module_v473 module_v474 module_v475 "
    "module_v476 module_v477 module_v478 module_v479 module_v480 "
    "module_v481 module_v482 module_v483 module_v484 module_v485 "
    "module_v486 module_v487 module_v488 module_v489 module_v490 "
    "module_v491 module_v492 module_v493 module_v494 module_v495 "
    "module_v496 module_v497 module_v498 module_v499 module_v500"
).split()

APPS_V3 = APPS_V5  # Alias compatibility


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
    """Page d'accueil — liens relatifs vers lire.html (lisible à l'écran)."""
    concept_links = "".join(
        f'<a href="lire.html#concept-{c.num}">{c.num}. {_esc(c.title)}</a>'
        for c in CONCEPTS
    )
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Gaia-Opal {VERSION} — 5 interfaces</title>
  <style>
    :root {{
      --bg: #120c08; --panel: #1e140e; --line: #6b4428;
      --accent: #f09040; --ink: #faf0e4; --muted: #d4a882;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Segoe UI', system-ui, sans-serif;
      background: var(--bg); color: var(--ink);
      font-size: 18px; line-height: 1.6;
      padding: 2rem 1.5rem; max-width: 40rem; margin: 0 auto;
    }}
    h1 {{ color: var(--accent); font-size: 1.75rem; margin: 0.5rem 0; }}
    .sub {{ color: var(--muted); margin-bottom: 1.5rem; font-size: 1.05rem; }}
    .badge {{
      display: inline-block; font-size: 0.75rem; font-weight: 700;
      text-transform: uppercase; letter-spacing: 0.1em;
      padding: 0.25rem 0.65rem; border-radius: 999px;
      border: 1px solid var(--accent); color: var(--accent);
    }}
    .cta {{
      display: block; text-align: center;
      padding: 1.1rem 1.5rem; margin: 1.25rem 0;
      background: rgba(240,144,64,0.15);
      border: 2px solid var(--accent); border-radius: 12px;
      color: var(--accent); font-size: 1.2rem; font-weight: 700;
      text-decoration: none;
    }}
    .cta:hover {{ background: rgba(240,144,64,0.25); }}
    .links {{ display: flex; flex-direction: column; gap: 0.5rem; }}
    .links a {{
      display: block; padding: 0.85rem 1rem;
      background: var(--panel); border: 1px solid var(--line);
      border-radius: 10px; color: var(--ink); text-decoration: none;
      font-size: 1.05rem; font-weight: 600;
    }}
    .links a:hover {{ border-color: var(--accent); color: var(--accent); }}
    .tip {{
      margin-top: 1.5rem; padding: 1rem;
      border-left: 4px solid var(--accent);
      background: rgba(240,144,64,0.08);
      font-size: 0.95rem; color: var(--muted);
    }}
    code {{ color: var(--accent); }}
  </style>
</head>
<body>
  <span class="badge">{VERSION}</span>
  <h1>5 interfaces unifiées</h1>
  <p class="sub">Fusion mode simple (7 agents) + mode expert (24 modules) en un seul parcours.</p>
  <div class="warn" style="background:rgba(224,128,112,0.15);border:2px solid #e08070;border-radius:10px;padding:1rem;margin:1rem 0;font-size:0.95rem;color:#f0c0b0">
    <strong>⚠ Dépôt GitHub privé</strong> — les liens « prévisualisation en ligne » ne fonctionnent pas.
    Utilisez <strong>LIRE.md sur GitHub</strong> (connecté) ou le bouton ci-dessous sur votre PC.
  </div>
  <a class="cta" href="lire.html">▶ Ouvrir sur ce PC (lire.html)</a>
  <p style="color:var(--muted);font-size:0.95rem;margin-bottom:0.5rem">Ou aller directement à :</p>
  <div class="links">{concept_links}</div>
  <div class="tip">
    <strong>Sur votre PC :</strong> double-cliquez
    <code>docs\\presentation\\alternatives-unifiees\\lire.html</code>
    — pas besoin d'internet.
  </div>
</body>
</html>"""


def _concept_screen_section(c: Concept) -> str:
    nav = "".join(f"<li>{_esc(n)}</li>" for n in c.navigation)
    mod = "".join(f"<li>{_esc(m)}</li>" for m in c.modules_access)
    pros = "".join(f"<li>{_esc(p)}</li>" for p in c.pros)
    cons = "".join(f"<li>{_esc(x)}</li>" for x in c.cons)
    return f"""
<section class="concept-block" id="concept-{c.num}">
  <div class="concept-num">Concept {c.num} / 5</div>
  <h2>{_esc(c.title)}</h2>
  <p class="concept-tagline">{_esc(c.tagline)}</p>
  <div class="card">
    <h3>Principe</h3>
    <p>{_esc(c.philosophy)}</p>
  </div>
  <div class="card">
    <h3>Aperçu interface</h3>
    {c.wireframe.replace('wf-unified', 'wf-screen').replace('class="wf-unified', 'class="wf-screen')}
  </div>
  <div class="card">
    <h3>Navigation</h3>
    <ul>{nav}</ul>
  </div>
  <div class="card">
    <h3>Accès aux 24 modules</h3>
    <ul>{mod}</ul>
  </div>
  <div class="card">
    <h3>Fusion agents (v3)</h3>
    <p>{_esc(c.agent_strategy)}</p>
    <div class="chips">
      <span class="chip on">Ga-ia</span><span class="chip on">Création</span>
      <span class="chip on">Connexion</span><span class="chip on">Quotidien</span>
      <span class="chip on">Paramètres</span>
      <span class="chip">Savoir (interne)</span><span class="chip">Vision (interne)</span>
      <span class="chip">Système (interne)</span><span class="chip">Ops (interne)</span>
    </div>
  </div>
  <div class="pros-cons">
    <div class="card pros"><h4>Avantages</h4><ul>{pros}</ul></div>
    <div class="card cons"><h4>Limites</h4><ul>{cons}</ul></div>
  </div>
  <p style="color:var(--muted);margin-top:0.75rem"><strong>Idéal pour :</strong> {_esc(c.best_for)}</p>
</section>"""


def build_lire_html() -> str:
    """Page unique lisible — polices grandes, scroll naturel."""
    nav = '<a href="#intro" class="on">Intro</a>'
    nav += "".join(f'<a href="#concept-{c.num}">{c.num}. {_esc(c.title)}</a>' for c in CONCEPTS)
    nav += '<a href="#synthese">Synthèse</a>'
    sections = "".join(_concept_screen_section(c) for c in CONCEPTS)
    compare_rows = "".join(
        f"<tr><td><strong>{c.num}. {_esc(c.title)}</strong></td>"
        f"<td>{_esc(c.tagline)}</td>"
        f"<td>{_esc(c.best_for)}</td></tr>"
        for c in CONCEPTS
    )
    css = css_unifiee_screen_bundle()
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Gaia-Opal {VERSION} — 5 interfaces unifiées (lisible)</title>
  <style>{css}</style>
</head>
<body>
  <header class="top-bar">
    <h1>Gaia-Opal · 5 interfaces unifiées</h1>
    <p>{VERSION} · Orange Rouille · {len(APPS_V3)} modules · texte agrandi pour lecture écran</p>
    <nav class="nav-pills">{nav}</nav>
  </header>
  <div class="wrap">
    <div class="hero" id="intro">
      <span class="tag">Document de conception</span>
      <h2>Un seul mode d'utilisation</h2>
      <p>Aujourd'hui Gaia-Opal propose <strong>deux interfaces</strong> : mode simple (chat + 7 agents) et mode expert (24 modules en 5 groupes). Ces 5 concepts proposent de tout fusionner en <strong>5 zones</strong> sans bascule visible.</p>
      <table class="matrix" style="margin-top:1.25rem">
        <tr><th>Zone</th><th>Rôle</th></tr>
        {''.join(f'<tr><td>{_esc(e)} {_esc(n)}</td><td>{_esc(d)}</td></tr>' for e, n, d in ZONES)}
      </table>
    </div>
    {sections}
    <section class="concept-block" id="synthese">
      <div class="concept-num">Synthèse</div>
      <h2>Comparaison &amp; recommandation</h2>
      <table class="matrix">
        <tr><th>#</th><th>Approche</th><th>Public</th></tr>
        {compare_rows}
      </table>
      <div class="synth-box">
        <h3>Recommandation hybride</h3>
        <p>Combiner le <strong>rail contextuel</strong> (concept 3) + le <strong>chat Ga-ia par défaut</strong> (concept 1) + la <strong>recherche rapide</strong> (concept 4). S'appuyer sur <code>settings_hub</code> V232 pour Paramètres. Supprimer le toggle Simple/Expert visible.</p>
      </div>
    </section>
  </div>
  <footer>Gaia-Opal {VERSION} · github.com/Eliian3009/Gaia-Supervisor</footer>
</body>
</html>"""


def build_lire_markdown() -> str:
    """Markdown lisible sur GitHub (dépôt privé — les liens externes ne marchent pas)."""
    zones = "\n".join(f"| {e} **{n}** | {d} |" for e, n, d in ZONES)
    parts = [
        f"# Gaia-Opal {VERSION} — 5 interfaces unifiées\n",
        "> **Comment lire ce document**\n"
        "> - **Sur GitHub** (connecté) : ce fichier s'affiche directement, lisible.\n"
        "> - **Sur votre PC** : double-cliquez `Lancer-Presentations-UI-Unifiee.bat` "
        "ou ouvrez `docs/presentation/alternatives-unifiees/lire.html`.\n"
        "> - Les liens htmlpreview **ne fonctionnent pas** — dépôt privé.\n",
        "## Contexte\n",
        "Gaia-Opal propose aujourd'hui **deux interfaces** :\n",
        "- **Mode simple** : chat + combo **7 agents** + tiroirs 🧠📷\n",
        f"- **Mode expert** : **{len(APPS_V3)} modules** en 5 groupes sidebar\n",
        "Objectif : **un seul mode**, 5 zones, sans bascule Simple/Expert visible.\n",
        "### Les 5 zones proposées\n",
        "| Zone | Rôle |\n|------|------|\n" + zones + "\n",
        "Nouveautés v3 : Mesh RJ45 (V224), sync iPhone (V227), OAuth QR (V228), "
        "settings_hub (V232), audit sécurité (V235).\n",
        "---\n",
    ]
    for c in CONCEPTS:
        nav = "\n".join(f"- {n}" for n in c.navigation)
        mod = "\n".join(f"- {m}" for m in c.modules_access)
        pros = "\n".join(f"- {p}" for p in c.pros)
        cons = "\n".join(f"- {x}" for x in c.cons)
        parts.append(f"""## Concept {c.num} — {c.title}

*{c.tagline}*

### Principe
{c.philosophy}

### Navigation
{nav}

### Accès aux {len(APPS_V3)} modules
{mod}

### Fusion agents
{c.agent_strategy}

**Avantages**
{pros}

**Limites**
{cons}

**Idéal pour :** {c.best_for}

---
""")
    compare = "\n".join(
        f"| {c.num} | **{c.title}** | {c.tagline} | {c.best_for} |"
        for c in CONCEPTS
    )
    parts.append(f"""## Synthèse

| # | Concept | Approche | Public |
|---|---------|----------|--------|
{compare}

### Recommandation hybride

Combiner :
1. **Rail contextuel** (concept 3) — structure desktop proche expert v3
2. **Chat Ga-ia par défaut** (concept 1) — écran d'accueil conversationnel
3. **Recherche rapide** (concept 4) — accès direct aux modules

S'appuyer sur `settings_hub` V232 pour la zone Paramètres. Supprimer le toggle Simple/Expert.

---

*Gaia-Opal {VERSION} · Document de conception · Eliian3009/Gaia-Supervisor*
""")
    return "\n".join(parts)


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    index_path = OUT_DIR / "index.html"
    index_path.write_text(build_index_html(), encoding="utf-8")
    print(f"OK: {index_path.relative_to(ROOT)}")
    viewer_path = OUT_DIR / "voir.html"
    viewer_path.write_text(build_viewer_html(), encoding="utf-8")
    print(f"OK: {viewer_path.relative_to(ROOT)}")
    lire_path = OUT_DIR / "lire.html"
    lire_path.write_text(build_lire_html(), encoding="utf-8")
    print(f"OK: {lire_path.relative_to(ROOT)} (lisible écran)")
    md_path = OUT_DIR / "LIRE.md"
    md_path.write_text(build_lire_markdown(), encoding="utf-8")
    print(f"OK: {md_path.relative_to(ROOT)} (GitHub privé)")
    for c in CONCEPTS:
        path = OUT_DIR / f"concept-{c.num:02d}-{c.slug}.html"
        path.write_text(build_concept_html(c), encoding="utf-8")
        pages = path.read_text(encoding="utf-8").count('class="page')
        print(f"OK: {path.name} (~{pages} pages)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
