#!/usr/bin/env python3
"""Génère TUTO-GAIA-OS-OPAL.pdf — tutoriel Gaia-Opal (sans web + Autopilot + intégrations)."""
from pathlib import Path
from datetime import datetime, timezone

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer,
    Table, TableStyle, HRFlowable, ListFlowable, ListItem,
)

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "TUTO-GAIA-OS-OPAL.pdf"
OUT_DOCS = ROOT / "docs" / "tuto" / "TUTO-GAIA-OS-OPAL.pdf"
OUT_ARTIFACT = Path("/opt/cursor/artifacts/TUTO-GAIA-OS-OPAL.pdf")

BG = colors.HexColor("#0a0e12")
PANEL = colors.HexColor("#141a20")
LINE = colors.HexColor("#2a3548")
ACCENT = colors.HexColor("#a8ffd0")
ACCENT2 = colors.HexColor("#6eaa8a")
TXT = colors.HexColor("#e0e4e8")
DIM = colors.HexColor("#8896a8")
GREEN = colors.HexColor("#5fd38a")
GOLD = colors.HexColor("#d4a853")

ss = getSampleStyleSheet()


def st(name, **kw):
    return ParagraphStyle(name, parent=ss["Normal"], **kw)


title = st("t", textColor=ACCENT, fontSize=22, spaceAfter=4, fontName="Helvetica-Bold")
sub = st("s", textColor=ACCENT2, fontSize=10, spaceAfter=10)
h1 = st("h1", textColor=ACCENT, fontSize=13, spaceBefore=12, spaceAfter=6, fontName="Helvetica-Bold")
h2 = st("h2", textColor=GOLD, fontSize=11, spaceBefore=8, spaceAfter=3, fontName="Helvetica-Bold")
body = st("b", textColor=TXT, fontSize=9.5, leading=13, spaceAfter=4)
dim = st("d", textColor=DIM, fontSize=8, leading=11, spaceAfter=2)
cell = st("c", textColor=TXT, fontSize=8.5, leading=11)
cell_h = st("ch", textColor=ACCENT, fontSize=8.5, leading=11, fontName="Helvetica-Bold")
ok = st("ok", textColor=GREEN, fontSize=9, leading=12)
code = st("code", textColor=GOLD, fontSize=9, leading=12, fontName="Courier", spaceAfter=4)


def paint_bg(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(BG)
    canvas.rect(0, 0, doc.pagesize[0], doc.pagesize[1], fill=1, stroke=0)
    canvas.setFillColor(DIM)
    canvas.setFont("Helvetica", 7)
    canvas.drawString(18 * mm, 10 * mm, "Gaia · Ga-ia Opal · sans web · Tutoriel")
    canvas.drawRightString(doc.pagesize[0] - 18 * mm, 10 * mm, f"p.{doc.page}")
    canvas.restoreState()


def rule(c=ACCENT, w=0.8):
    return HRFlowable(width="100%", thickness=w, color=c, spaceBefore=2, spaceAfter=8)


def card(lines):
    t = Table([[Paragraph(l, body)] for l in lines], colWidths=[170 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PANEL),
        ("BOX", (0, 0), (-1, -1), 0.5, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def table(headers, rows, widths):
    data = [[Paragraph(h, cell_h) for h in headers]]
    for row in rows:
        data.append([Paragraph(str(c), cell) for c in row])
    t = Table(data, colWidths=widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PANEL),
        ("BACKGROUND", (0, 1), (-1, -1), BG),
        ("BOX", (0, 0), (-1, -1), 0.5, LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.3, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
doc = BaseDocTemplate(
    str(OUT), pagesize=A4,
    leftMargin=16 * mm, rightMargin=16 * mm,
    topMargin=14 * mm, bottomMargin=16 * mm,
    title="Tutoriel Ga-ia OS / Gaia-Opal",
)
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=paint_bg)])

story = []
story += [
    Paragraph("GAIA", title),
    Paragraph("Tutoriel — Ga-ia OS / Gaia-Opal", sub),
    Paragraph(
        f"Companion offline Julien · sans web · Autopilot autonome · {now}",
        dim,
    ),
    rule(),
]

story += [Paragraph("0. En une minute", h1)]
story += [card([
    "<b>Gaia-OS</b> = boot kernel + services. <b>Gaia-Opal</b> = interface native PyQt6 (21 apps).",
    "<b>Chemin principal</b> : <font face='Courier'>python os.py native</font> — pas de SPA web.",
    "<b>Cluster</b> : PC Puissance 10.0.0.1 ↔ Mini-PC 10.0.0.2 (RJ45, pas de VM).",
    "<b>Chat / Terminal manuels</b> : Trust=0 (confirm + HMAC pour force / envoi mail).",
    "<b>Autopilot ON</b> : policy autonomous — bypass confirms <i>uniquement</i> sur chemin agent_loop.",
])]

story += [Paragraph("1. Lancement", h1)]
story += [Paragraph("python os.py native", code)]
story += [Paragraph("python gaia_opal.py", code)]
story += [Paragraph(
    "Réseau : auto windows (Mini-PC) ou sim (cloud). Forcer : "
    "<font face='Courier'>GAIA_NET_BACKEND=sim</font>",
    body,
)]
story += [Paragraph(
    "Thème défaut : <b>Gaia Crystal</b> · Brand sidebar : Gaia / Ga-ia · identité Julien.",
    body,
)]

story += [Paragraph("2. Hub Cube + navigation", h1)]
story += [Paragraph(
    "Sidebar = toutes les apps. Cube : raccourcis faces + modules (Autopilot, Skills, "
    "Code Graph, Deploy, Sense, World, Fleet…). Preview à droite. "
    "Thèmes : Claude Sepia · Gaia Crystal · Ga-ia Violet.",
    body,
)]

story += [Paragraph("3. Autopilot", h1)]
story += [card([
    "App <b>Autopilot</b> : ON / OFF / Kill / Enqueue / Tick / Audit",
    "Chat : <font face='Courier'>autopilot on</font> · <font face='Courier'>goal &lt;texte&gt;</font> · "
    "<font face='Courier'>autopilot kill</font>",
    "Kill-switch env : <font face='Courier'>GAIA_AUTOPILOT=0</font>",
    "Audit : data/autopilot/audit.jsonl (local, gitignoré)",
])]

story += [Paragraph("4. Apps agentiques (nouvelles)", h1)]
story += [table(
    ["App", "Rôle", "Bridge / skill"],
    [
        ["Autopilot", "File d'objectifs + audit", "core/autopilot.py"],
        ["Skills", "Hub SKILL.md + ADHD", "core/skills.py"],
        ["Code Graph", "Impact radius SIM", "code_review_graph_bridge"],
        ["Deploy", "Openship oblien SIM", "openship_deploy"],
        ["Sense", "RuView présence SIM", "ruview_bridge"],
        ["World", "Briefs WorldMonitor SIM", "worldmonitor_feed"],
        ["Fleet", "Orca multi-goals SIM", "orca_orchestrator"],
    ],
    [32 * mm, 70 * mm, 68 * mm],
)]

story += [Paragraph("5. Apps classiques", h1)]
story += [table(
    ["App", "Actions clés", "Trust"],
    [
        ["Réseau", "Scan / connect Wi‑Fi+BT ; Forcer = dialog", "manuel Trust=0"],
        ["Courriel", "draft + confirm_send + HMAC", "manuel Trust=0"],
        ["Agenda", "CRUD daily_agent + overview", "local"],
        ["Terminal", "ToolRegistry JSON ; bloque force/confirm_send", "Trust=0"],
        ["Santé", "diagnose / présence / snapshot / nœuds", "safe"],
        ["Voix / Vision / Maison", "TTS, caméras, domotique stub", "safe"],
        ["Fichiers / Rêves / 3D / GitHub / Chat", "RAG, dreams, STL, repos, NL", "safe"],
    ],
    [42 * mm, 88 * mm, 40 * mm],
)]

story += [Paragraph("6. Chat — commandes utiles", h1)]
story += [Paragraph(
    "• <font face='Courier'>help</font> · <font face='Courier'>tools</font> · "
    "<font face='Courier'>skills</font> · <font face='Courier'>skill &lt;nom&gt;</font><br/>"
    "• <font face='Courier'>adhd on</font> / <font face='Courier'>adhd off</font><br/>"
    "• <font face='Courier'>autopilot on|off|kill</font> · <font face='Courier'>goal …</font><br/>"
    "• <font face='Courier'>scan wifi</font> · <font face='Courier'>cluster</font> · "
    "<font face='Courier'>!wifi_scan</font><br/>"
    "• NL via Ollama si disponible (Puissance)",
    body,
)]

story += [Paragraph("7. Intégrations (10)", h1)]
story += [Paragraph("Détail : docs/INTEGRATIONS.md", dim)]
story += [table(
    ["ID", "Source", "Gaia"],
    [
        ["pi", "badlogic/pi-mono", "skill pi-harness"],
        ["ruview", "ruvnet/RuView", "ruview_bridge + Sense"],
        ["openship", "oblien/openship", "openship_deploy + Deploy"],
        ["crg", "tirth8205/code-review-graph", "CRG bridge + Code Graph"],
        ["adhd", "ayghri/i-have-adhd", "skill + toggle"],
        ["orca", "stablyai/orca", "orca_orchestrator + Fleet"],
        ["omniroute", "OmniRoute", "omniroute_local (Ollama/mesh)"],
        ["matt", "mattpocock/skills", "skills/engineering/*"],
        ["world", "koala73/worldmonitor", "worldmonitor_feed + World"],
        ["book", "bojieli/ai-agent-book", "skill agent-formula"],
    ],
    [28 * mm, 72 * mm, 70 * mm],
)]

story += [Paragraph("8. Matrice validation (extrait)", h1)]
story += [table(
    ["Test", "Résultat"],
    [
        ["wifi_scan / force (SIM)", "PASS"],
        ["bt_scan / pair / connect (SIM)", "PASS"],
        ["Apps Opal build+refresh", "PASS"],
        ["test_integrations_smoke.py", "PASS (10 / 19 skills / 21 apps)"],
        ["test_autopilot_autonomous.py", "PASS (audit + kill-switch)"],
    ],
    [110 * mm, 60 * mm],
)]
story += [Paragraph("Journal : TEST_LOG.md", ok)]

story += [Paragraph("9. Sur le Mini-PC (matériel réel)", h1)]
story += [card([
    "1. Brancher RJ45 / Wi‑Fi Windows sur le LAN.",
    "2. Lancer <font face='Courier'>python os.py native</font> (sans GAIA_NET_BACKEND=sim).",
    "3. Backend auto → windows (netsh / Get-PnpDevice).",
    "4. Même UI ; forçage manuel toujours avec avertissement.",
    "5. Autopilot : activer seulement si tu acceptes les mutations sans confirm.",
])]

story += [Spacer(1, 6)]
story += [rule(ACCENT2, 0.5)]
story += [Paragraph(
    "Sources : docs/tuto/TUTO-GAIA-OS-OPAL.md · docs/INTEGRATIONS.md · ETAT-PROJET.md · "
    "PR https://github.com/Eliian3009/Gaia-Supervisor/pull/4",
    dim,
)]

doc.build(story)

for dest in (OUT_DOCS, OUT_ARTIFACT):
    try:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(OUT.read_bytes())
        print(f"OK {dest}")
    except Exception as e:
        print(f"skip {dest}: {e}")
print(f"OK {OUT}")
