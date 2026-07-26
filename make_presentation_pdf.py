#!/usr/bin/env python
# Génère un PDF de présentation de Gaia-Supervisor (thème sombre Hermes).
# Factuel : basé sur 08-Tests (24/24 puis 42/42) + ROADMAP-M1-M10.
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, PageBreak, HRFlowable)

OUT = r"C:\Users\sangoku\Documents\Gaia-Vault\03-Projects\Gaia-Supervisor\GAIA-Supervisor-Presentation.pdf"

# palette Hermes — thème "nous" (défaut actuel), mode sombre (darkColors)
# source: hermes-agent/apps/desktop/src/themes/presets.ts (nousTheme.darkColors)
BG = colors.HexColor("#0D2F86")       # background (bleu nuit profond)
PANEL = colors.HexColor("#12378F")     # card
LINE = colors.HexColor("#3158AD")      # border
AMBER = colors.HexColor("#FFE6CB")      # primary / titre (crème psyche)
AMBER2 = colors.HexColor("#B5C7F3")     # mutedForeground / sous-titres (bleu clair)
TXT = colors.HexColor("#FFE6CB")        # foreground (crème)
DIM = colors.HexColor("#B5C7F3")       # mutedForeground
ACCENT = colors.HexColor("#1540B1")     # accent (psyché blue)
GREEN = colors.HexColor("#5fd38a")      # statut LIVRÉ (vert, usage courant)
RED = colors.HexColor("#C0473A")        # destructive (rouge Hermes dark)

ss = getSampleStyleSheet()
def st(name, **kw):
    base = kw.pop("parent", ss["Normal"])
    return ParagraphStyle(name, parent=base, **kw)

title = st("t", parent=ss["Title"], textColor=AMBER, fontSize=26, spaceAfter=4, alignment=0)
sub = st("s", textColor=AMBER, fontSize=11, spaceAfter=10)
h1 = st("h1", textColor=AMBER, fontSize=15, spaceBefore=12, spaceAfter=6)
h2 = st("h2", textColor=AMBER, fontSize=12, spaceBefore=8, spaceAfter=3, fontName="Helvetica-Bold")
body = st("b", textColor=TXT, fontSize=10, leading=14, spaceAfter=5)
dim = st("d", textColor=DIM, fontSize=8.5, leading=11)
bullet = st("bu", textColor=TXT, fontSize=10, leading=13, leftIndent=10, bulletIndent=0, spaceAfter=2)

from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate
doc = BaseDocTemplate(OUT, pagesize=A4,
                      leftMargin=18*mm, rightMargin=18*mm,
                      topMargin=16*mm, bottomMargin=16*mm,
                      title="Gaia-Supervisor — Présentation")
# Frame plein-page (sans background) ; le fond est peint par onPage (PageTemplate).
_frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height,
               id="main", showBoundary=0)
W = doc.width

def _paint_bg(canvas, doc_):
    """Peint TOUTE la page (marges incluses) avec la couleur Hermes (nous dark)."""
    canvas.saveState()
    canvas.setFillColor(BG)
    canvas.rect(0, 0, doc_.pagesize[0], doc_.pagesize[1], fill=1, stroke=0)
    canvas.restoreState()

def rule(c=AMBER, w=1.0):
    return HRFlowable(width="100%", thickness=w, color=c, spaceBefore=2, spaceAfter=6)

def card(lines, bg=PANEL):
    t = Table([[Paragraph(l, body)] for l in lines], colWidths=[W])
    t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,-1),bg),
        ("BOX",(0,0),(-1,-1),0.5,LINE),
        ("LEFTPADDING",(0,0),(-1,-1),8),("RIGHTPADDING",(0,0),(-1,-1),8),
        ("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4),
    ]))
    return t

story = []
# ---------- Page 1 : titre + vision ----------
story += [Paragraph("GAIA·SUPERVISOR", title),
          Paragraph("Compagnon IA local · 100% offline · privacy-first", sub),
          rule()]
story += [Paragraph("Qu'est-ce que c'est ?", h1)]
story += [card([
    "Un superviseur personnel qui tourne sur ta machine, sans aucune donnée externe.",
    "Flux caméra en direct, vision par IA, reconnaissance faciale, voix (STT/TTS),",
    "et bientôt un agent quotidien (agenda, présence, accompagnement).",
    "Tout est local : modèles sur disque D:\\Gaia, aucun appel cloud.",
])]
story += [Spacer(1,6), Paragraph("Principes fondateurs", h1)]
for b in [
    "100% OFFLINE — aucune donnée ne sort de la machine.",
    "ROBUSTESSE > performance brute — pensé pour tourner sans bug.",
    "SÉCURITÉ DÉFENSIVE uniquement — jamais offensif.",
    "LOCABILITÉ — fonctionne depuis une clef USB / D:\\Gaia.",
]:
    story += [Paragraph("• "+b, bullet)]
story += [Spacer(1,8), Paragraph("Stack technique", h1)]
story += [card([
    "Python 3.11 · FastAPI (serveur local) · OpenCV (cv2 4.9 contrib) · faceNet (embeddings)",
    "Ollama (gemma4:12b vision, qwen/nemotron LLM) · faster-whisper (STT) · Piper (TTS)",
    "FFmpeg (capture dshow → MJPEG) · MediaMTX (routage RTSP/HLS) · Docker (tests isolés)",
])]

story += [PageBreak()]

# ---------- Page 2 : milestones ----------
story += [Paragraph("Feuille de route (M1 → M10)", h1), rule()]
def badge(ok):
    return ("<font color='#5fd38a'>✅ LIVRÉ</font>" if ok=="done"
            else "<font color='#ffb347'>🔧 EN COURS</font>" if ok=="wip"
            else "<font color='#8a8780'>📋 PLANIFIÉ</font>")
rows = [
    ["M1", "Supervision caméra + vision", badge("done")],
    ["M2", "Reconnaissance faciale (Haar + faceNet)", badge("done")],
    ["M3", "Voix STT/TTS local (faster-whisper, Piper)", badge("wip")],
    ["M4", "Agent quotidien (agenda, présence, accompagnateur)", badge("plan")],
    ["M5", "Orchestration domotique (Home Assistant / n8n)", badge("plan")],
    ["M6", "Mémoire & apprentissage (RAG vault, par individu)", badge("plan")],
    ["M7", "Présence proactive & alertes (moteur de règles)", badge("plan")],
    ["M8", "Multi-modalité & documents (RAG PDF/photos)", badge("plan")],
    ["M9", "Sécurité défensive locale (audit, verrouillage)", badge("plan")],
    ["M10","Companion unifié type JARVIS (Tailscale)", badge("plan")],
]
data = [[Paragraph("<b>#</b>", dim), Paragraph("<b>Fonctionnalité</b>", dim), Paragraph("<b>État</b>", dim)]] + \
       [[Paragraph(r[0], body), Paragraph(r[1], body), Paragraph(r[2], body)] for r in rows]
t = Table(data, colWidths=[14*mm, W-14*mm-34*mm, 34*mm])
t.setStyle(TableStyle([
    ("BACKGROUND",(0,0),(-1,0),PANEL),
    ("ROWBACKGROUNDS",(0,1),(-1,-1),[BG,PANEL]),
    ("LINEBELOW",(0,0),(-1,-1),0.3,LINE),
    ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
    ("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4),
]))
story += [t]

story += [PageBreak()]

# ---------- Page 3 : qualité / tests ----------
story += [Paragraph("Qualité & tests automatisés", h1), rule()]
story += [card([
    "Harnais Docker isolé (python:3.11-slim + cv2 4.9 == venv Gaia) pour ne pas",
    "fuite la version cv2 5.0 du venv Hermes.",
    "Journal de test vivant dans Obsidian (08-Tests) : INDEX + Archives par type d'erreur.",
])]
story += [Spacer(1,6), Paragraph("Bilan des tests (one-shot)", h2)]
story += [card([
    "Run élargi : 24/24 PASS (sécu path-traversal, M3 voix, vrai visage Eliian, calibrage seuil).",
    "Run intégration (inspiré Projet-JARVIS) : 42/42 PASS (backup intégrité, diag matériel,",
    "    rag_judge isolé, skills injection, safe_join renforcé).",
    "Seuil de similarité faciale COS_MATCH = 0.60 validé empiriquement (T12) :",
    "    sépare bruit (0.54) et pose/miroir (0.88).",
])]
story += [Spacer(1,6), Paragraph("Sécurité défensive", h2)]
story += [card([
    "security_utils.safe_join() : garde-fou path-traversal (bloque ../, absolu, null byte, symlink).",
    "Aucun endpoint ne sert un fichier utilisateur (vérif code) → pas de vulnérabilité exposée.",
    "Inspiration THREAT_MODEL d'Odysseus pour la M9 (audit, verrouillage caméra).",
])]

story += [PageBreak()]

# ---------- Page 4 : architecture + inspirations ----------
story += [Paragraph("Architecture", h1), rule()]
story += [card([
    "supervisor.py (FastAPI) : UI rétro sombre + endpoints /api/* (devices, run, describe,",
    "    faces, recognize, voice/*, agenda, agent/test).",
    "devices.py : énumération caméras (OpenCV dshow) + micros/enceintes (sounddevice).",
    "face_engine.py : Haar (détection) + faceNet (embeddings 128-d) + clustering par individu.",
    "voice_engine.py : faster-whisper (STT) + Piper (TTS) + ajustement de la voix par retour.",
    "daily_agent.py : agenda JSON + agent LLM (M4).",
])]
story += [Spacer(1,6), Paragraph("Inspirations (recherche)", h2)]
for b in [
    "Projet-JARVIS (MIT, même ADN offline) : RAG auto-apprenant + rag_judge isolé,",
    "    architecture hexagonale, skills injectables, backup intégrité → M4/M6/M7/M9.",
    "Odysseus (AGPL) : THREAT_MODEL.md comme template de sécu défensive (M9),",
    "    launcher Windows portable (systray) pour M10.",
]:
    story += [Paragraph("• "+b, bullet)]
story += [Spacer(1,10), Paragraph("Note de vérification", h2)]
story += [card([
    "Tous les tests sont AD-HOC (relance Docker réelle), jamais une \"suite green\" continue.",
    "Scripts de vérif temporaires dans %TEMP% (hermes-verify-*), supprimés après preuve.",
    "Caméra / flux HLS live : marqués MANUEL (non automatisables en headless).",
], bg=BG)]

from reportlab.platypus import PageTemplate
doc.addPageTemplates([PageTemplate(id="main", frames=[_frame], onPage=_paint_bg)])
doc.build(story)
print("PDF ecrit:", OUT, os.path.getsize(OUT), "bytes")
