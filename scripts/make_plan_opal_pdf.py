#!/usr/bin/env python3
"""Génère PLAN-DEV-OPAL.pdf — synthèse plan interface Opal + OS agentique."""
from pathlib import Path
from datetime import datetime, timezone

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer,
    Table, TableStyle, HRFlowable, KeepTogether,
)

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "PLAN-DEV-OPAL.pdf"
OUT_ARTIFACT = Path("/opt/cursor/artifacts/PLAN-DEV-OPAL.pdf")

# Thème Gaia Crystal (sombre, vert cristallin — pas le défaut violet IA)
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


def paint_bg(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(BG)
    canvas.rect(0, 0, doc.pagesize[0], doc.pagesize[1], fill=1, stroke=0)
    canvas.setFillColor(DIM)
    canvas.setFont("Helvetica", 7)
    canvas.drawString(18 * mm, 10 * mm, "Gaia-Opal · Trust=0 · offline-first")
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
    title="Gaia-Opal — Plan interface + OS agentique + Maj1",
)
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=paint_bg)])
W = doc.width

story = []
story += [
    Paragraph("GAIA·OPAL", title),
    Paragraph("Plan — Interface + OS agentique + kit Maj1", sub),
    Paragraph(f"Branche cursor/gaia-os-apps-fonctionnel-4a04 · {now}", dim),
    rule(),
]

story += [Paragraph("1. Cible", h1)]
story += [card([
    "<b>UI primaire</b> : gaia_opal.py (PyQt6, 14 apps via apps/registry.py)",
    "<b>Entrée</b> : python os.py native — ou os.py start si Vision/caméra (:8001)",
    "<b>Cluster</b> : 2 PC RJ45 — PC Puissance 10.0.0.1 ↔ Mini-PC 10.0.0.2 (pas de VM)",
    "<b>Norme</b> : Trust=0, offline-first, gaia_common.ok/err, jetons HMAC force/confirm_send",
    "<b>Maj1</b> : kit injection LLM/RAG/Proxy (Ollama local uniquement)",
])]

story += [Paragraph("2. Architecture", h1)]
story += [table(
    ["Couche", "Rôle", "Entry"],
    [
        ["Gaia-OS", "Boot kernel + 4 services", "os.py / kernel/boot.py"],
        ["Gaia-Opal", "Hub UI native 14 apps", "gaia_opal.py"],
        ["apps/", "User-space panels", "apps/registry.py"],
        ["ToolRegistry", "~136+ outils Maj1", "kernel/tool.py"],
        ["Cluster", "Topo RJ45 2 nœuds", "kernel/node.py"],
        ["Maj1", "LLM/RAG/Proxy offline", "Maj1/ + modules/*"],
    ],
    [32 * mm, 70 * mm, 68 * mm],
)]

story += [Paragraph("3. Phases livrées", h1)]
story += [table(
    ["Phase", "Contenu", "Statut"],
    [
        ["0 Topo", "2 nœuds, ping portable, garde rj45_only, ClusterIndicator", "FAIT"],
        ["1 Shell", "Cube→nav Opal, PreviewPane, chat open_app, status :8001", "FAIT"],
        ["2 Apps", "Network / Mail / Agenda / Health (UI humaine + Brut)", "FAIT"],
        ["3a Boot", "config, gaia_boot, agent_loop, auto_eval (_abstract=False)", "FAIT"],
        ["3b Chat", "Intents + Ollama ; dispatch_task via ToolRegistry", "FAIT"],
        ["4 Trust", "HMAC force/confirm_send ; GAIA_BASE portable ; registry path", "FAIT"],
        ["5 Valid.", "pytest 12 passed ; TEST_LOG ; PLAN-DEV-OPAL.md ; tuto", "FAIT"],
        ["Maj1", "7 modules LLM/RAG/Proxy + inject_maj1.py 7/7 OK", "FAIT"],
    ],
    [28 * mm, 110 * mm, 32 * mm],
)]

story += [Paragraph("4. Interface Opal — comportement", h1)]
story += [Paragraph(
    "• Sidebar 14 apps · thèmes Claude Sepia / Gaia Crystal / Ga-ia Violet<br/>"
    "• Cube : clic face → switch_app_by_id (plus de modales gaia_app)<br/>"
    "• Preview droite : sélection réseau / agenda / mail → aperçu<br/>"
    "• Chat : « scan wifi », « cluster », « tools », NL Ollama si dispo<br/>"
    "• Status : Serveur :8001 OK|hors-ligne (apps locales OK) · RJ45 10.0.0.1↔10.0.0.2",
    body,
)]

story += [Paragraph("5. Maj1 — kit LLM / RAG / Proxy", h1)]
story += [card([
    "<b>Norme</b> : offline Trust=0 — Ollama local / PC Puissance, pas de provider cloud",
    "<b>Docs</b> : Maj1/INJECT.md · Maj1/requirements-maj1.txt (deps optionnelles)",
    "<b>Vérif</b> : python Maj1/inject_maj1.py → <b>7/7 OK</b>",
])]
story += [table(
    ["Module", "Rôle", "Dep"],
    [
        ["vector_store", "Store vecteurs local (cosinus)", "stdlib"],
        ["litellm_pipeline", "Chat → Ollama (LiteLLM si présent)", "litellm"],
        ["proxy_manager", "Routage direct/mesh ollama_base", "stdlib"],
        ["instructor_pipeline", "Sorties structurées JSON", "instructor"],
        ["outlines_pipeline", "Contraintes / choix (regex fallback)", "outlines"],
        ["dspy_pipeline", "Mini-programmes Q→A", "dspy"],
        ["crawl4ai_store", "Ingest texte/URL → docs locaux", "crawl4ai"],
    ],
    [42 * mm, 88 * mm, 40 * mm],
)]

story += [Paragraph("6. Preuves (cloud SIM)", h1)]
story += [Paragraph(
    "Opal : QT_QPA_PLATFORM=offscreen GAIA_NET_BACKEND=sim "
    "python3 -m pytest tests/test_review_fixes.py tests/test_network_bt_sim.py "
    "tests/test_apps_smoke.py tests/test_opal_plan.py -q",
    dim,
)]
story += [Paragraph("Opal : <b>12 passed</b> · ToolRegistry 136 · boot 4 services", ok)]
story += [Paragraph("Maj1 : python Maj1/inject_maj1.py → <b>7/7 OK</b>", ok)]

story += [Paragraph("7. Suite (hors cloud)", h1)]
story += [card([
    "Validation Mini-PC Windows réelle (netsh / RJ45 up / Ollama sur Puissance)",
    "OAuth Microsoft (bloqueur externe)",
    "MCP / autonomie poussée dans apps Opal dédiées",
    "pip install -r Maj1/requirements-maj1.txt (optionnel, sur Mini-PC/Puissance)",
])]

story += [Paragraph("8. Fichiers clés", h1)]
story += [Paragraph(
    "PLAN-DEV-OPAL.md · ETAT-PROJET.md · ANALYSE-FONCTIONNALITES.md · TEST_LOG.md<br/>"
    "Maj1/INJECT.md · Maj1/inject_maj1.py · modules/*_pipeline.py · vector_store · crawl4ai_store<br/>"
    "gaia_opal.py · gaia_chat.py · ui_cube.py · apps/* · boot/* · kernel/node.py<br/>"
    "core/confirm_tokens.py · docs/tuto/TUTO-GAIA-OS-OPAL.md<br/>"
    "PR : https://github.com/Eliian3009/Gaia-Supervisor/pull/4",
    body,
)]

story += [Spacer(1, 8)]
story += [rule(ACCENT2, 0.5)]
story += [Paragraph(
    "Lancement : python os.py native  |  python gaia_opal.py  |  python Maj1/inject_maj1.py",
    dim,
)]

doc.build(story)

# Copie artefact si possible
try:
    OUT_ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
    OUT_ARTIFACT.write_bytes(OUT.read_bytes())
    print(f"OK {OUT}")
    print(f"OK {OUT_ARTIFACT}")
except Exception as e:
    print(f"OK {OUT} (artifact skip: {e})")
