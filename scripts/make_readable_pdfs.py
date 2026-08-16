#!/usr/bin/env python3
"""Génère des PDF lisibles (fond clair, DejaVu, A4) — Tutoriel + Plan Gaia-Opal."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    ListFlowable,
    ListItem,
    PageBreak,
    PageTemplate,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent
ARTIFACT = Path("/opt/cursor/artifacts")

# Fonts (FR accents)
pdfmetrics.registerFont(TTFont("DejaVu", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DejaVuBold", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DejaVuMono", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"))
pdfmetrics.registerFont(TTFont("DejaVuSerif", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"))
pdfmetrics.registerFont(TTFont("DejaVuSerifBold", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"))

# Readable light theme
INK = colors.HexColor("#1a1f24")
MUTED = colors.HexColor("#4a5560")
ACCENT = colors.HexColor("#0d5c4d")
ACCENT_SOFT = colors.HexColor("#e6f4f0")
LINE = colors.HexColor("#c5d0d8")
HEAD_BG = colors.HexColor("#f0f4f6")
CODE_BG = colors.HexColor("#f4f6f8")
WHITE = colors.white

ss = getSampleStyleSheet()


def S(name, **kw):
    return ParagraphStyle(name, parent=ss["Normal"], **kw)


cover_brand = S(
    "cover_brand", fontName="DejaVuSerifBold", fontSize=36, textColor=ACCENT,
    alignment=TA_CENTER, spaceAfter=8, leading=42,
)
cover_title = S(
    "cover_title", fontName="DejaVuBold", fontSize=18, textColor=INK,
    alignment=TA_CENTER, spaceAfter=6, leading=24,
)
cover_sub = S(
    "cover_sub", fontName="DejaVu", fontSize=11, textColor=MUTED,
    alignment=TA_CENTER, spaceAfter=4, leading=15,
)
h1 = S(
    "h1r", fontName="DejaVuBold", fontSize=14, textColor=ACCENT,
    spaceBefore=16, spaceAfter=8, leading=18,
)
h2 = S(
    "h2r", fontName="DejaVuBold", fontSize=11.5, textColor=INK,
    spaceBefore=10, spaceAfter=5, leading=15,
)
body = S(
    "bodyr", fontName="DejaVu", fontSize=10, textColor=INK,
    leading=14, spaceAfter=5, alignment=TA_JUSTIFY,
)
bullet = S(
    "bulletr", fontName="DejaVu", fontSize=10, textColor=INK,
    leading=13, leftIndent=4,
)
dim = S(
    "dimr", fontName="DejaVu", fontSize=8.5, textColor=MUTED,
    leading=11, spaceAfter=3,
)
cell = S("cellr", fontName="DejaVu", fontSize=8.5, textColor=INK, leading=11)
cell_h = S("cellhr", fontName="DejaVuBold", fontSize=8.5, textColor=ACCENT, leading=11)
code_style = S(
    "coder", fontName="DejaVuMono", fontSize=9, textColor=INK,
    leading=12, backColor=CODE_BG, leftIndent=6, rightIndent=6,
    spaceBefore=4, spaceAfter=8,
)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.4)
    y = 12 * mm
    canvas.line(18 * mm, y + 4 * mm, doc.pagesize[0] - 18 * mm, y + 4 * mm)
    canvas.setFillColor(MUTED)
    canvas.setFont("DejaVu", 8)
    canvas.drawString(18 * mm, y, "Gaia · Ga-ia Opal — document lisible")
    canvas.drawRightString(doc.pagesize[0] - 18 * mm, y, f"{doc.page}")
    canvas.restoreState()


def rule():
    return HRFlowable(width="100%", thickness=1, color=ACCENT, spaceBefore=4, spaceAfter=10)


def thin_rule():
    return HRFlowable(width="100%", thickness=0.4, color=LINE, spaceBefore=6, spaceAfter=8)


def p(text, style=body):
    return Paragraph(text, style)


def code_block(text: str):
    return Preformatted(text.rstrip() + "\n", code_style)


def tbl(headers, rows, widths):
    data = [[Paragraph(h, cell_h) for h in headers]]
    for row in rows:
        data.append([Paragraph(str(c), cell) for c in row])
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HEAD_BG),
        ("BACKGROUND", (0, 1), (-1, -1), WHITE),
        ("BOX", (0, 0), (-1, -1), 0.6, LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.35, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def callout(lines: list[str]):
    inner = [[Paragraph(l, body)] for l in lines]
    t = Table(inner, colWidths=[170 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), ACCENT_SOFT),
        ("BOX", (0, 0), (-1, -1), 0.8, ACCENT),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def bullets(items: list[str]):
    return ListFlowable(
        [ListItem(Paragraph(i, bullet), leftIndent=12, bulletColor=ACCENT) for i in items],
        bulletType="bullet",
        start="•",
        leftIndent=16,
        bulletFontName="DejaVu",
        bulletFontSize=10,
    )


def build_doc(path: Path, title: str, story: list):
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=18 * mm,
        title=title,
        author="Gaia-Opal",
    )
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return path.stat().st_size


def build_tuto() -> Path:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    story: list = []
    story += [
        Spacer(1, 28 * mm),
        p("GAIA", cover_brand),
        p("Tutoriel — Ga-ia OS / Gaia-Opal", cover_title),
        p("Companion offline · interface native sans web · Autopilot", cover_sub),
        p(f"Julien · cluster RJ45 · {now}", cover_sub),
        Spacer(1, 8 * mm),
        rule(),
        Spacer(1, 6 * mm),
        callout([
            "<b>Document lisible</b> — fond clair, police DejaVu, A4.",
            "Chemin principal : <font face='DejaVuMono'>python os.py native</font>",
            "Source Markdown : <font face='DejaVuMono'>docs/tuto/TUTO-GAIA-OS-OPAL.md</font>",
        ]),
        PageBreak(),
    ]

    story += [p("1. En une minute", h1), thin_rule()]
    story += [p(
        "Gaia-OS est le hub système (boot kernel + services). "
        "Gaia-Opal est l’interface desktop native PyQt6 qui héberge les apps. "
        "Le mode recommandé est <b>sans web</b> : pas besoin du SPA Supervisor "
        "pour l’usage quotidien."
    )]
    story += [bullets([
        "<b>Lancer</b> : <font face='DejaVuMono'>python os.py native</font> ou <font face='DejaVuMono'>python gaia_opal.py</font>",
        "<b>Cluster</b> : PC Puissance <font face='DejaVuMono'>10.0.0.1</font> ↔ Mini-PC <font face='DejaVuMono'>10.0.0.2</font> (RJ45, pas de VM)",
        "<b>Chat / Terminal manuels</b> : Trust=0 (confirmation + jeton HMAC pour force Wi‑Fi / envoi mail)",
        "<b>Autopilot ON</b> : policy autonomous — bypass des confirms <i>uniquement</i> sur le chemin <font face='DejaVuMono'>agent_loop</font>",
        "<b>Kill-switch</b> : chat <font face='DejaVuMono'>autopilot kill</font> ou env <font face='DejaVuMono'>GAIA_AUTOPILOT=0</font>",
    ])]

    story += [p("2. Lancement", h1), thin_rule()]
    story += [p("Sur le Mini-PC ou en cloud SIM :")]
    story += [code_block(
        "# Interface native (recommandé)\n"
        "python os.py native\n"
        "# équivalent\n"
        "python gaia_opal.py\n\n"
        "# Forcer le backend réseau SIM (cloud / VM)\n"
        "set GAIA_NET_BACKEND=sim   # Windows\n"
        "export GAIA_NET_BACKEND=sim  # Linux"
    )]
    story += [p(
        "Thème par défaut : <b>Gaia Crystal</b>. Sidebar : marque <b>Gaia / Ga-ia</b>, "
        "identité Julien, badge Autopilot. Trois thèmes commutables : Claude Sepia, "
        "Gaia Crystal, Ga-ia Violet."
    )]

    story += [p("3. Hub Cube", h1), thin_rule()]
    story += [p(
        "Le Cube est le tableau de bord central. Les raccourcis ouvrent les apps Opal "
        "(plus de fenêtres modales séparées). Le panneau Preview à droite montre un "
        "aperçu contextuel (réseau, agenda, audit Autopilot, briefs…)."
    )]
    story += [p("Apps agentiques (nouvelles)", h2)]
    story += [tbl(
        ["App", "Rôle", "Commandes / outils"],
        [
            ["Autopilot", "File d’objectifs, audit, kill-switch", "ON / OFF / Kill / Enqueue / Tick"],
            ["Skills", "Hub SKILL.md + mode ADHD", "Lister / Match / ADHD"],
            ["Code Graph", "Rayon d’impact code (SIM)", "Build / Impact / Context"],
            ["Deploy", "Openship (oblien) SIM", "List / Status / Deploy"],
            ["Sense", "RuView présence Wi‑Fi CSI (SIM)", "Presence / Claim-check"],
            ["World", "Briefs WorldMonitor (cache/SIM)", "Brief world|tech|energy"],
            ["Fleet", "Orca multi-goals (SIM)", "Spawn / Status"],
        ],
        [32 * mm, 58 * mm, 80 * mm],
    )]

    story += [p("4. Autopilot — mode autonome", h1), thin_rule()]
    story += [callout([
        "<b>Attention</b> : avec Autopilot ON (policy autonomous), les actions mutatives "
        "issues de la boucle agent (deploy, force, etc.) ne demandent plus de confirmation UI. "
        "Le chat et le Terminal manuels restent Trust=0.",
    ])]
    story += [p("Activer / utiliser", h2)]
    story += [code_block(
        "# Dans le Chat Opal\nautopilot on\ngoal Diagnostiquer le cluster\nautopilot kill\n\n"
        "# Ou app Autopilot : boutons ON → Enqueue → Tick → Audit"
    )]
    story += [bullets([
        "Queue locale : <font face='DejaVuMono'>data/autopilot/goal_queue.json</font>",
        "Journal : <font face='DejaVuMono'>data/autopilot/audit.jsonl</font>",
        "Coupe d’urgence env : <font face='DejaVuMono'>GAIA_AUTOPILOT=0</font>",
    ])]

    story += [p("5. Chat — commandes utiles", h1), thin_rule()]
    story += [tbl(
        ["Commande", "Effet"],
        [
            ["help / aide", "Liste des commandes"],
            ["tools / outils", "Catalogue ToolRegistry"],
            ["skills / skill &lt;nom&gt;", "Skills Agent Skills (SKILL.md)"],
            ["adhd on / adhd off", "Style de réponses ADHD-friendly"],
            ["autopilot on|off|kill", "Contrôle Autopilot"],
            ["goal &lt;texte&gt;", "Ajoute un objectif à la queue"],
            ["scan wifi / cluster", "Intent + ouverture app"],
            ["!wifi_scan", "Appel direct d’un outil"],
        ],
        [55 * mm, 115 * mm],
    )]

    story += [p("6. Réseau Wi‑Fi & Bluetooth", h1), thin_rule()]
    story += [p(
        "App <b>Réseau</b>. Backend auto <font face='DejaVuMono'>windows</font> sur Mini-PC, "
        "ou <font face='DejaVuMono'>sim</font> en cloud. Le forçage (SSID inconnu, mdp manquant) "
        "exige toujours un dialogue d’avertissement + jeton HMAC en usage manuel."
    )]
    story += [tbl(
        ["Action", "Comportement"],
        [
            ["Scanner Wi‑Fi", "Liste SSID + signal + sécurité"],
            ["Connecter", "Mot de passe si WPA ; Open sans mdp"],
            ["Forcer", "Contourne garde-fous après confirmation dialog"],
            ["Scanner BT", "Appareils proches (SIM ou Windows)"],
            ["Appairer / Sync / Connecter", "Même logique force + warning"],
        ],
        [45 * mm, 125 * mm],
    )]

    story += [p("7. Autres apps", h1), thin_rule()]
    story += [tbl(
        ["App", "À retenir"],
        [
            ["Agenda", "CRUD local daily_agent + overview smart_agenda"],
            ["Courriel", "Brouillon puis confirm_send + HMAC (manuel)"],
            ["Terminal", "ToolRegistry JSON ; bloque force / confirm_send / module.function"],
            ["Santé", "Diagnose, présence, télémétrie, nœuds cluster"],
            ["Voix / Vision / Maison", "TTS, caméras, domotique locale / stub"],
            ["Fichiers / Rêves / 3D / GitHub", "RAG, dreams, STL, recherche repos"],
        ],
        [45 * mm, 125 * mm],
    )]

    story += [p("8. Les 10 intégrations", h1), thin_rule()]
    story += [p("Adapters offline — pas de clone de monorepos. Détail : docs/INTEGRATIONS.md")]
    story += [tbl(
        ["ID", "Source", "Dans Gaia"],
        [
            ["pi", "badlogic/pi-mono", "skill pi-harness"],
            ["ruview", "ruvnet/RuView", "ruview_bridge + app Sense"],
            ["openship", "oblien/openship", "openship_deploy + app Deploy"],
            ["crg", "tirth8205/code-review-graph", "bridge SIM + Code Graph"],
            ["adhd", "ayghri/i-have-adhd", "skill + toggle chat"],
            ["orca", "stablyai/orca", "orca_orchestrator + Fleet"],
            ["omniroute", "OmniRoute", "omniroute_local (Ollama / mesh)"],
            ["matt", "mattpocock/skills", "skills/engineering/*"],
            ["world", "koala73/worldmonitor", "worldmonitor_feed + World"],
            ["book", "bojieli/ai-agent-book", "skill agent-formula"],
        ],
        [28 * mm, 62 * mm, 80 * mm],
    )]

    story += [p("9. Validation & Mini-PC", h1), thin_rule()]
    story += [p("Preuves cloud (SIM)", h2)]
    story += [code_block(
        "PYTHONPATH=. python3 test_integrations_smoke.py\n"
        "PYTHONPATH=. python3 test_autopilot_autonomous.py"
    )]
    story += [p("Sur le Mini-PC (matériel réel)", h2)]
    story += [bullets([
        "Brancher RJ45 / Wi‑Fi Windows sur le LAN.",
        "Lancer <font face='DejaVuMono'>python os.py native</font> sans <font face='DejaVuMono'>GAIA_NET_BACKEND=sim</font>.",
        "Backend auto → windows (netsh / Get-PnpDevice).",
        "Même UI ; forçage manuel toujours avec avertissement.",
        "N’active Autopilot que si tu acceptes les mutations sans confirm.",
    ])]
    story += [Spacer(1, 8)]
    story += [thin_rule()]
    story += [p(
        "Journal : TEST_LOG.md · État : ETAT-PROJET.md · "
        "PR : https://github.com/Eliian3009/Gaia-Supervisor/pull/4",
        dim,
    )]

    out = ROOT / "TUTO-GAIA-OS-OPAL.pdf"
    size = build_doc(out, "Tutoriel Ga-ia OS / Gaia-Opal", story)
    (ROOT / "docs" / "tuto" / "TUTO-GAIA-OS-OPAL.pdf").write_bytes(out.read_bytes())
    try:
        ARTIFACT.mkdir(parents=True, exist_ok=True)
        (ARTIFACT / "TUTO-GAIA-OS-OPAL.pdf").write_bytes(out.read_bytes())
    except Exception:
        pass
    print(f"TUTO {out} ({size} bytes, ~readable light)")
    return out


def build_plan() -> Path:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    story: list = []
    story += [
        Spacer(1, 28 * mm),
        p("GAIA", cover_brand),
        p("Plan de développement — Opal + OS agentique", cover_title),
        p("Interface native · intégrations · Autopilot autonome · Maj1", cover_sub),
        p(f"Branche cursor/gaia-os-apps-fonctionnel-4a04 · {now}", cover_sub),
        Spacer(1, 8 * mm),
        rule(),
        PageBreak(),
    ]

    story += [p("1. Cible", h1), thin_rule()]
    story += [callout([
        "<b>UI primaire</b> : gaia_opal.py (PyQt6, 21 apps via apps/registry.py)",
        "<b>Entrée</b> : python os.py native — sans SPA web au quotidien",
        "<b>Cluster</b> : 10.0.0.1 ↔ 10.0.0.2 (RJ45)",
        "<b>Autopilot</b> : policy autonomous sur agent_loop ; Trust=0 hors boucle",
        "<b>Maj1</b> : kit LLM/RAG/Proxy Ollama local uniquement",
    ])]

    story += [p("2. Architecture", h1), thin_rule()]
    story += [tbl(
        ["Couche", "Rôle", "Entry"],
        [
            ["Gaia-OS", "Boot kernel + services", "os.py / boot/*"],
            ["Gaia-Opal", "Hub UI native 21 apps", "gaia_opal.py"],
            ["Autopilot", "Queue goals + O‑R‑A‑V", "core/autopilot.py"],
            ["Integrations", "10 adapters offline", "core/integrations_registry.py"],
            ["ToolRegistry", "Outils modules", "kernel/tool.py"],
            ["Maj1", "LLM/RAG/Proxy offline", "Maj1/ + modules/*"],
        ],
        [35 * mm, 70 * mm, 65 * mm],
    )]

    story += [p("3. Phases livrées", h1), thin_rule()]
    story += [tbl(
        ["Phase", "Contenu", "Statut"],
        [
            ["Topo / Shell", "2 nœuds, Cube→nav, Preview, thèmes", "FAIT"],
            ["Apps classiques", "Network, Mail, Agenda, Health, …", "FAIT"],
            ["Boot / Chat", "4 services + intents + Ollama", "FAIT"],
            ["Trust=0 manuel", "HMAC force / confirm_send", "FAIT"],
            ["Maj1", "7 modules inject 7/7", "FAIT"],
            ["Skills", "Agent Skills SKILL.md", "FAIT"],
            ["10 intégrations", "Bridges + skills vendors", "FAIT"],
            ["Autopilot B", "Queue, audit, kill-switch", "FAIT"],
            ["Apps agentiques", "7 panels + UI personnalisée", "FAIT"],
            ["Tuto PDF", "Document lisible clair", "FAIT"],
        ],
        [35 * mm, 100 * mm, 35 * mm],
    )]

    story += [p("4. Preuves", h1), thin_rule()]
    story += [code_block(
        "python3 test_integrations_smoke.py   # PASS 10 / 19 skills / 21 apps\n"
        "python3 test_autopilot_autonomous.py # PASS audit + kill-switch\n"
        "python3 make_readable_pdfs.py        # régénère les PDF lisibles"
    )]
    story += [p("Voir TEST_LOG.md et ETAT-PROJET.md.", dim)]

    story += [p("5. Suite hors cloud", h1), thin_rule()]
    story += [bullets([
        "Validation Mini-PC Windows réelle (netsh / RJ45 / Ollama Puissance)",
        "Package code-review-graph réel si installé",
        "ESP32 RuView live au-delà du SIM",
        "OAuth Microsoft (bloqueur externe)",
    ])]

    out = ROOT / "PLAN-DEV-OPAL.pdf"
    size = build_doc(out, "Plan Gaia-Opal — OS agentique", story)
    try:
        ARTIFACT.mkdir(parents=True, exist_ok=True)
        (ARTIFACT / "PLAN-DEV-OPAL.pdf").write_bytes(out.read_bytes())
    except Exception:
        pass
    print(f"PLAN {out} ({size} bytes, ~readable light)")
    return out


if __name__ == "__main__":
    t = build_tuto()
    pth = build_plan()
    # Verify extractable text
    from pypdf import PdfReader
    for path in (t, pth):
        r = PdfReader(str(path))
        text = "\n".join((pg.extract_text() or "") for pg in r.pages)
        print(f"VERIFY {path.name}: {len(r.pages)} pages, {len(text)} chars text")
        assert len(r.pages) >= 2, path
        assert "GAIA" in text and len(text) > 800, path.name
    print("OK readable PDFs")
