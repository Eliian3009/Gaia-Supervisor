#!/usr/bin/env python3
"""Génère docs/presentation/interfaces.html depuis modules_tutorials.json."""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "docs" / "presentation" / "modules_tutorials.json"
TRUST_PATH = ROOT / "docs" / "presentation" / "trust_by_module.json"
OUT_PATH = ROOT / "docs" / "presentation" / "interfaces.html"

GROUP_COLORS: dict[str, str] = {
    "hub": "#1d4ed8",
    "dev": "#6d28d9",
    "integ": "#0e7490",
    "quotidien": "#047857",
    "systeme": "#b45309",
    "creation": "#be185d",
}

WIREFRAMES: dict[str, str] = {
    "cube": """<div class="shell"><div class="shell-main" style="flex-direction:row;gap:6px">
      <div class="wf-cube" style="flex:2">🧊 Cube 2.5D<br>6 faces</div>
      <div class="wf-dock"><div class="wf-btn">1. Preparation</div><div class="wf-btn">2. Arborescence</div>
      <div class="wf-btn">💬 Chat</div><div class="wf-btn">🚀 Autopilot</div></div></div></div>""",
    "chat": """<div class="shell"><div class="shell-main">
      <div class="wf-row"><span class="wf-title">Chat Ga-ia</span><span class="wf-combo">Ollama ▾</span></div>
      <div class="wf-chat"><div class="wf-bubble user">scan wifi</div><div class="wf-bubble agent">✅ 12 réseaux</div></div>
      <div class="wf-row"><div class="wf-input">Demande…</div><div class="wf-btn primary">Envoyer</div></div>
    </div></div>""",
    "autopilot": """<div class="shell"><div class="shell-main">
      <div class="wf-status">Autopilot OFF · queue=0</div>
      <div class="wf-row"><div class="wf-btn primary">ON</div><div class="wf-btn">OFF</div><div class="wf-btn danger">Kill</div></div>
      <div class="wf-row"><div class="wf-input">Objectif…</div><div class="wf-btn primary">Enqueue</div></div>
      <div class="wf-area">{"status": "success"}</div></div></div>""",
    "skills": """<div class="shell"><div class="shell-main">
      <div class="wf-row"><div class="wf-input">match…</div><div class="wf-btn">Lister</div><div class="wf-btn">Match</div></div>
      <div class="wf-split"><div class="wf-list"><div class="wf-list-item sel">gaia-reorg</div></div>
      <div class="wf-area"># SKILL.md</div></div></div></div>""",
    "terminal": """<div class="shell"><div class="shell-main">
      <div class="wf-row"><div class="wf-input">wifi_scan</div><div class="wf-btn primary">Exécuter</div></div>
      <div class="wf-area">{"ok": true}</div></div></div>""",
    "codegraph": """<div class="shell"><div class="shell-main">
      <div class="wf-input">fichiers.csv</div>
      <div class="wf-row"><div class="wf-btn">Build</div><div class="wf-btn">Impact</div></div>
      <div class="wf-area">impact radius</div></div></div>""",
    "deploy": """<div class="shell"><div class="shell-main">
      <div class="wf-warn">⚠ via Autopilot</div><div class="wf-input">gaia-opal</div>
      <div class="wf-row"><div class="wf-btn primary">Enqueue</div><div class="wf-btn danger">Try ✕</div></div>
    </div></div>""",
    "github": """<div class="shell"><div class="shell-main">
      <div class="wf-row"><div class="wf-input">Recherche</div></div>
      <div class="wf-btn primary">search_repos</div><div class="wf-area">items[]</div></div></div>""",
    "sense": """<div class="shell"><div class="shell-main">
      <div class="wf-input">salon</div>
      <div class="wf-row"><div class="wf-btn primary">Présence</div><div class="wf-btn">Monitor</div></div>
    </div></div>""",
    "world": """<div class="shell"><div class="shell-main">
      <div class="wf-row"><span class="wf-combo">world ▾</span><div class="wf-btn primary">Brief</div></div>
      <div class="wf-area">RSS brief…</div></div></div>""",
    "fleet": """<div class="shell"><div class="shell-main">
      <div class="wf-warn">⚠ Autopilot only</div><div class="wf-area">goal/ligne</div>
      <div class="wf-btn primary">Enqueue fleet</div></div></div>""",
    "agenda": """<div class="shell"><div class="shell-main">
      <div class="wf-row"><div class="wf-input">Tâche</div><div class="wf-input short">08:00</div><div class="wf-btn primary">Ajouter</div></div>
      <div class="wf-list"><div class="wf-list-item sel">08:00 Café</div></div></div></div>""",
    "mail": """<div class="shell"><div class="shell-main">
      <div class="wf-tabs"><div class="wf-tab on">Brouillon</div><div class="wf-tab">Boîte</div></div>
      <div class="wf-input">À / Sujet</div><div class="wf-btn primary">Confirmer envoi…</div></div></div>""",
    "files": """<div class="shell"><div class="shell-main">
      <div class="wf-input">Question RAG</div>
      <div class="wf-row"><div class="wf-btn primary">Query</div><div class="wf-btn">Indexer</div></div>
    </div></div>""",
    "dreams": """<div class="shell"><div class="shell-main">
      <div class="wf-row"><div class="wf-btn primary">Rêver</div><div class="wf-btn">Illustrer</div></div>
      <div class="wf-area">dream + image PNG</div></div></div>""",
    "network": """<div class="shell"><div class="shell-main">
      <div class="wf-tabs"><div class="wf-tab on">Wi-Fi</div><div class="wf-tab">BT</div></div>
      <div class="wf-list"><div class="wf-list-item sel">GaiaNet -72dBm</div></div>
      <div class="wf-btn primary">Scanner</div></div></div>""",
    "health": """<div class="shell"><div class="shell-main">
      <div class="wf-list"><div class="wf-list-item">PC 10.0.0.1 online</div></div>
      <div class="wf-row"><div class="wf-btn primary">Diagnose</div><div class="wf-btn">Stack OS</div></div>
    </div></div>""",
    "vision": """<div class="shell"><div class="shell-main">
      <div class="wf-btn primary">Caméras</div><div class="wf-list"><div class="wf-list-item">USB Cam 0</div></div>
    </div></div>""",
    "voice": """<div class="shell"><div class="shell-main">
      <div class="wf-input">Texte…</div><div class="wf-btn primary">Speak</div></div></div>""",
    "home": """<div class="shell"><div class="shell-main">
      <div class="wf-row"><div class="wf-btn primary">Lister</div><div class="wf-btn">Toggle</div></div>
      <div class="wf-list"><div class="wf-list-item sel">light.salon on</div></div></div></div>""",
    "studio3d": """<div class="shell"><div class="shell-main">
      <div class="wf-input">Prompt 3D…</div><div class="wf-btn primary">Générer STL</div>
      <div class="wf-area">models/part.stl</div></div></div>""",
}

CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
  --bg: #f4f6f8;
  --paper: #ffffff;
  --panel: #f8fafb;
  --panel2: #eef2f6;
  --line: #d8e0e8;
  --line-soft: #e8edf2;
  --ink: #0f172a;
  --muted: #5b6b7c;
  --accent: #0f766e;
  --accent-light: #ccfbf1;
  --accent-dark: #115e59;
  --green: #059669;
  --red: #dc2626;
  --gold: #b45309;
  --blue: #2563eb;
  --shadow: 0 4px 24px rgba(15, 23, 42, 0.08);
  --shadow-sm: 0 1px 4px rgba(15, 23, 42, 0.06);
  --radius: 12px;
  --radius-sm: 8px;
}

* { box-sizing: border-box; margin: 0; padding: 0; }

body {
  font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
  background: var(--bg);
  color: var(--ink);
  line-height: 1.5;
  font-size: 10pt;
  -webkit-font-smoothing: antialiased;
}

/* ── Pages pleines (PDF) ── */
.page {
  background: var(--paper);
  max-width: 210mm;
  margin: 0 auto 1.5rem;
  padding: 0;
  box-shadow: var(--shadow);
  page-break-after: always;
  break-after: page;
  overflow: hidden;
}
.page:last-child { page-break-after: auto; break-after: auto; }

/* ── Couverture ── */
.page-cover {
  min-height: 277mm;
  display: flex;
  flex-direction: column;
  background: linear-gradient(155deg, #0f766e 0%, #115e59 38%, #134e4a 100%);
  color: #fff;
  position: relative;
}
.page-cover::before {
  content: '';
  position: absolute;
  inset: 0;
  background:
    radial-gradient(ellipse 80% 50% at 100% 0%, rgba(255,255,255,0.12) 0%, transparent 60%),
    radial-gradient(ellipse 60% 40% at 0% 100%, rgba(0,0,0,0.15) 0%, transparent 50%);
  pointer-events: none;
}
.cover-inner {
  position: relative;
  z-index: 1;
  flex: 1;
  display: flex;
  flex-direction: column;
  padding: 22mm 20mm 18mm;
}
.cover-brand {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: auto;
}
.cover-logo {
  width: 52px; height: 52px;
  background: rgba(255,255,255,0.15);
  border: 2px solid rgba(255,255,255,0.35);
  border-radius: 14px;
  display: flex; align-items: center; justify-content: center;
  font-size: 1.6rem;
  backdrop-filter: blur(4px);
}
.cover-brand-text { font-size: 0.85rem; font-weight: 600; letter-spacing: 0.04em; text-transform: uppercase; opacity: 0.9; }
.cover-brand-sub { font-size: 0.72rem; opacity: 0.65; font-weight: 400; text-transform: none; letter-spacing: 0; }
.cover-hero { margin: 2rem 0 1.5rem; }
.cover-hero h1 {
  font-size: 2.15rem;
  font-weight: 700;
  line-height: 1.15;
  letter-spacing: -0.02em;
  margin-bottom: 0.75rem;
}
.cover-hero .sub {
  font-size: 1.05rem;
  opacity: 0.88;
  font-weight: 400;
  max-width: 32em;
  line-height: 1.55;
}
.cover-kpis {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 0.65rem;
  margin-top: 2rem;
}
.kpi {
  background: rgba(255,255,255,0.12);
  border: 1px solid rgba(255,255,255,0.22);
  border-radius: var(--radius-sm);
  padding: 0.75rem 0.85rem;
  text-align: center;
  backdrop-filter: blur(4px);
}
.kpi strong { display: block; font-size: 1.35rem; font-weight: 700; }
.kpi span { font-size: 0.68rem; opacity: 0.8; text-transform: uppercase; letter-spacing: 0.05em; }
.cover-footer {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  padding-top: 1.5rem;
  border-top: 1px solid rgba(255,255,255,0.2);
  font-size: 0.78rem;
  opacity: 0.75;
}
.cover-version {
  display: inline-block;
  padding: 0.3rem 0.85rem;
  background: rgba(255,255,255,0.18);
  border: 1px solid rgba(255,255,255,0.3);
  border-radius: 20px;
  font-weight: 600;
  font-size: 0.75rem;
}

/* ── Sommaire ── */
.page-toc { padding: 18mm 20mm; min-height: 277mm; }
.page-toc h2 {
  font-size: 1.5rem;
  color: var(--accent-dark);
  margin-bottom: 0.35rem;
  font-weight: 700;
}
.page-toc .toc-sub { color: var(--muted); font-size: 0.88rem; margin-bottom: 1.5rem; }
.toc-group { margin-bottom: 1.1rem; page-break-inside: avoid; }
.toc-group-title {
  font-size: 0.72rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--accent);
  margin-bottom: 0.45rem;
  padding-bottom: 0.3rem;
  border-bottom: 2px solid var(--accent-light);
}
.toc-items { list-style: none; }
.toc-items li {
  display: flex;
  align-items: baseline;
  gap: 0.5rem;
  padding: 0.28rem 0;
  font-size: 0.88rem;
}
.toc-items .toc-icon { flex-shrink: 0; width: 1.4rem; text-align: center; }
.toc-items .toc-name { flex: 1; color: var(--ink); font-weight: 500; }
.toc-items .toc-dots { flex: 1; border-bottom: 1px dotted var(--line); min-width: 1rem; margin: 0 0.25rem; }
.toc-items .toc-page { color: var(--muted); font-size: 0.8rem; font-variant-numeric: tabular-nums; }

/* ── Guide d'utilisation ── */
.page-guide { padding: 16mm 20mm; min-height: 277mm; }
.page-guide h2 {
  font-size: 1.35rem;
  color: var(--accent-dark);
  margin-bottom: 0.5rem;
  font-weight: 700;
}
.guide-lead { color: var(--muted); margin-bottom: 1.25rem; font-size: 0.92rem; }
.guide-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-bottom: 1.25rem; }
.guide-block {
  background: var(--panel);
  border: 1px solid var(--line-soft);
  border-radius: var(--radius-sm);
  padding: 0.9rem 1rem;
}
.guide-block h3 { font-size: 0.78rem; font-weight: 700; color: var(--accent-dark); margin-bottom: 0.5rem; text-transform: uppercase; letter-spacing: 0.04em; }
.guide-block ul { margin-left: 1.1rem; color: var(--muted); font-size: 0.85rem; }
.guide-block li { margin: 0.25rem 0; }
.legend {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.5rem;
}
.legend span {
  padding: 0.45rem 0.65rem;
  border-radius: var(--radius-sm);
  border: 1px solid var(--line-soft);
  background: var(--paper);
  font-size: 0.78rem;
  font-weight: 500;
}
.legend .tuto-l { border-left: 4px solid var(--blue); }
.legend .res-l { border-left: 4px solid var(--green); }
.legend .nl-l { border-left: 4px solid var(--gold); }
.legend .trust-l { border-left: 4px solid var(--red); }

/* ── Séparateur de section ── */
.page-section {
  min-height: 277mm;
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 20mm;
  position: relative;
  overflow: hidden;
}
.page-section .section-band {
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 8mm;
}
.page-section .section-num {
  font-size: 4.5rem;
  font-weight: 700;
  color: var(--line-soft);
  line-height: 1;
  margin-bottom: 0.5rem;
}
.page-section h2 {
  font-size: 2rem;
  font-weight: 700;
  color: var(--ink);
  margin-bottom: 0.5rem;
  letter-spacing: -0.02em;
}
.page-section .section-desc { color: var(--muted); font-size: 0.95rem; margin-bottom: 2rem; max-width: 28em; }
.section-modules {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 0.5rem;
}
.section-mod-chip {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.55rem 0.75rem;
  background: var(--panel);
  border: 1px solid var(--line-soft);
  border-radius: var(--radius-sm);
  font-size: 0.82rem;
  font-weight: 500;
}

/* ── Fiche module (1 page) ── */
.page-module { min-height: 277mm; display: flex; flex-direction: column; }
.module-top {
  padding: 10mm 16mm 8mm;
  border-bottom: 1px solid var(--line-soft);
  display: flex;
  align-items: flex-start;
  gap: 1rem;
}
.module-top .group-badge {
  display: inline-block;
  font-size: 0.62rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.07em;
  color: #fff;
  padding: 0.25rem 0.55rem;
  border-radius: 4px;
  margin-bottom: 0.4rem;
}
.module-top .icon-wrap {
  width: 48px; height: 48px;
  background: var(--panel);
  border: 1px solid var(--line-soft);
  border-radius: 12px;
  display: flex; align-items: center; justify-content: center;
  font-size: 1.5rem;
  flex-shrink: 0;
}
.module-top .meta { flex: 1; min-width: 0; }
.module-top h3 { font-size: 1.2rem; font-weight: 700; color: var(--ink); margin-bottom: 0.15rem; letter-spacing: -0.01em; }
.module-top .file { font-family: 'JetBrains Mono', Consolas, monospace; font-size: 0.68rem; color: var(--muted); }
.module-top .purpose { font-size: 0.85rem; color: var(--muted); margin-top: 0.35rem; line-height: 1.45; }

.module-body {
  flex: 1;
  display: grid;
  grid-template-columns: 1.05fr 0.95fr;
  gap: 0;
  padding: 0;
}
.col-tuto {
  padding: 8mm 12mm 8mm 16mm;
  display: flex;
  flex-direction: column;
  gap: 0.55rem;
  border-right: 1px solid var(--line-soft);
}
.col-wire {
  padding: 8mm 16mm 8mm 12mm;
  display: flex;
  flex-direction: column;
  background: var(--panel);
}
.wire-label {
  font-size: 0.65rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--muted);
  margin-bottom: 0.5rem;
}

.box {
  border-radius: var(--radius-sm);
  padding: 0.6rem 0.75rem;
  font-size: 0.82rem;
  border: 1px solid var(--line-soft);
  background: var(--paper);
}
.box h4 {
  font-size: 0.62rem;
  text-transform: uppercase;
  letter-spacing: 0.07em;
  margin-bottom: 0.35rem;
  font-weight: 700;
  display: flex;
  align-items: center;
  gap: 0.35rem;
}
.box-tuto { border-left: 3px solid var(--blue); }
.box-tuto h4 { color: var(--blue); }
.box-result { border-left: 3px solid var(--green); }
.box-result h4 { color: var(--green); }
.box-nl { border-left: 3px solid var(--gold); }
.box-nl h4 { color: var(--gold); }

.module-trust {
  padding: 6mm 16mm 10mm;
  border-top: 1px solid var(--line-soft);
  background: linear-gradient(180deg, #fef7f6 0%, var(--paper) 100%);
}
.module-trust h4 {
  font-size: 0.62rem;
  text-transform: uppercase;
  letter-spacing: 0.07em;
  color: var(--red);
  font-weight: 700;
  margin-bottom: 0.4rem;
}
.trust-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem; }
.trust-summary {
  grid-column: 1 / -1;
  font-size: 0.82rem;
  color: var(--muted);
  padding: 0.45rem 0.65rem;
  background: rgba(220, 38, 38, 0.06);
  border-radius: var(--radius-sm);
  border: 1px solid rgba(220, 38, 38, 0.12);
}
.trust-col h5 {
  font-size: 0.6rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--red);
  margin-bottom: 0.3rem;
  font-weight: 700;
}
.trust-code { list-style: none; font-size: 0.74rem; }
.trust-code li {
  margin: 0.28rem 0;
  padding: 0.3rem 0.45rem;
  background: var(--paper);
  border-radius: 4px;
  border: 1px solid var(--line-soft);
  color: var(--muted);
}
.trust-code code {
  font-family: 'JetBrains Mono', Consolas, monospace;
  font-size: 0.7rem;
  color: var(--ink);
  font-weight: 500;
}
.trust-code .note { display: block; font-size: 0.68rem; margin-top: 0.1rem; color: var(--muted); }
.trust-alt { list-style: none; font-size: 0.74rem; }
.trust-alt li {
  margin: 0.28rem 0;
  padding: 0.3rem 0.45rem;
  background: var(--paper);
  border-radius: 4px;
  border: 1px solid var(--line-soft);
}
.trust-alt strong { display: block; font-size: 0.72rem; color: var(--ink); font-weight: 600; }
.trust-alt .how { display: block; color: var(--muted); margin: 0.1rem 0; font-size: 0.7rem; }
.trust-alt code {
  font-family: 'JetBrains Mono', Consolas, monospace;
  font-size: 0.65rem;
  color: var(--gold);
}

.steps { list-style: none; counter-reset: step; }
.steps li {
  counter-increment: step;
  display: flex;
  gap: 0.5rem;
  margin: 0.32rem 0;
  align-items: flex-start;
  color: var(--muted);
  font-size: 0.8rem;
}
.steps li::before {
  content: counter(step);
  background: var(--accent);
  color: #fff;
  font-weight: 700;
  font-size: 0.62rem;
  min-width: 1.25rem;
  height: 1.25rem;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 0.08rem;
}
.cmd-list { list-style: none; font-size: 0.78rem; }
.cmd-list li {
  padding: 0.12rem 0;
  font-family: 'JetBrains Mono', Consolas, monospace;
  color: var(--ink);
}
.cmd-list li::before { content: '› '; color: var(--gold); font-family: 'Inter', sans-serif; }

/* Wireframes */
.shell {
  background: #0f172a;
  border: 1px solid #1e293b;
  border-radius: var(--radius-sm);
  overflow: hidden;
  font-size: 0.58rem;
  min-height: 130px;
  flex: 1;
  display: flex;
  box-shadow: var(--shadow-sm);
}
.shell-main { flex: 1; padding: 8px; display: flex; flex-direction: column; gap: 4px; }
.wf-title { color: #5eead4; font-weight: 600; }
.wf-row { display: flex; gap: 3px; flex-wrap: wrap; align-items: center; }
.wf-btn { background: #1e293b; border: 1px solid #334155; border-radius: 3px; padding: 2px 6px; color: #94a3b8; }
.wf-btn.primary { border-color: #5eead4; color: #5eead4; }
.wf-btn.danger { border-color: #f87171; color: #f87171; }
.wf-input { background: #0a0e14; border: 1px solid #334155; border-radius: 3px; padding: 3px 6px; color: #64748b; flex: 1; }
.wf-input.short { flex: 0 0 40px; }
.wf-area { background: #0a0e14; border: 1px solid #334155; border-radius: 3px; min-height: 36px; padding: 4px; color: #475569; font-family: monospace; font-size: 0.55rem; }
.wf-tabs { display: flex; gap: 2px; }
.wf-tab { padding: 2px 5px; background: #1e293b; border: 1px solid #334155; color: #94a3b8; }
.wf-tab.on { border-color: #5eead4; color: #5eead4; }
.wf-list { background: #0a0e14; border: 1px solid #334155; border-radius: 3px; padding: 3px; }
.wf-list-item { background: #1e293b; padding: 2px 4px; margin-bottom: 2px; color: #94a3b8; border-radius: 2px; }
.wf-list-item.sel { border-left: 2px solid #5eead4; }
.wf-combo { background: #1e293b; border: 1px solid #334155; padding: 2px 5px; color: #94a3b8; }
.wf-cube { background: radial-gradient(ellipse, #1e293b, #0f172a); border: 1px solid #334155; border-radius: 4px; display: flex; align-items: center; justify-content: center; color: #64748b; min-height: 70px; text-align: center; }
.wf-dock { display: flex; flex-direction: column; gap: 3px; flex: 1; }
.wf-chat { display: flex; flex-direction: column; gap: 3px; flex: 1; }
.wf-bubble { border-radius: 5px; padding: 3px 6px; font-size: 0.55rem; max-width: 85%; }
.wf-bubble.user { background: #292524; color: #60a5fa; align-self: flex-end; }
.wf-bubble.agent { background: #171412; color: #5eead4; align-self: flex-start; }
.wf-status { color: #4ade80; font-size: 0.55rem; }
.wf-warn { color: #fbbf24; font-size: 0.55rem; }
.wf-split { display: flex; gap: 4px; flex: 1; }

.shell-big { min-height: 140px; margin-top: 0.5rem; }
.shell-big .shell-side { width: 70px; background: #1e293b; border-right: 1px solid #334155; padding: 8px; font-size: 0.48rem; color: #94a3b8; }
.shell-big .shell-preview { width: 90px; background: #1e293b; border-left: 1px solid #334155; padding: 8px; font-size: 0.48rem; color: #94a3b8; }
.shell-big .shell-main { flex: 1; padding: 12px; display: flex; align-items: center; justify-content: center; color: #64748b; border-right: 1px solid #334155; }

.screen-only-footer {
  text-align: center;
  padding: 1.5rem;
  color: var(--muted);
  font-size: 0.8rem;
}

@media print {
  body { background: #fff; }
  .page { box-shadow: none; margin: 0; max-width: none; }
  .screen-only-footer { display: none; }
  * { -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }
  .page-module, .page-cover, .page-toc, .page-guide, .page-section {
    page-break-inside: avoid;
    break-inside: avoid;
  }
}

@page {
  size: A4 portrait;
  margin: 0;
}
"""


def esc(s: str) -> str:
    return html.escape(s)


def render_trust_section(mid: str, m: dict, trust_map: dict[str, dict]) -> str:
    td = trust_map.get(mid) or {}
    summary = td.get("summary") or m.get("trust") or ""

    code_html = ""
    code_refs = td.get("code_refs") or []
    if code_refs:
        items = []
        for ref in code_refs:
            path = esc(ref.get("path", ""))
            fn = esc(ref.get("fn", ""))
            note = esc(ref.get("note", ""))
            items.append(
                f'<li><code>{path}</code> → <code>{fn}</code>'
                f'<span class="note">{note}</span></li>'
            )
        code_html = f'<div class="trust-col"><h5>Code concerné</h5><ul class="trust-code">{"".join(items)}</ul></div>'

    alt_html = ""
    alts = td.get("alternatives") or []
    if alts:
        items = []
        for alt in alts:
            want = esc(alt.get("want", ""))
            how = esc(alt.get("how", ""))
            code = esc(alt.get("code", ""))
            items.append(
                f'<li><strong>↔ {want}</strong>'
                f'<span class="how">{how}</span>'
                f'<code>{code}</code></li>'
            )
        alt_html = f'<div class="trust-col"><h5>Alternatives</h5><ul class="trust-alt">{"".join(items)}</ul></div>'

    return f"""<section class="module-trust">
  <h4>🔒 Trust &amp; précautions</h4>
  <div class="trust-grid">
    <p class="trust-summary">{esc(summary)}</p>
    {code_html}
    {alt_html}
  </div>
</section>"""


def render_module(m: dict, trust_map: dict[str, dict], group_title: str, group_id: str) -> str:
    mid = m["id"]
    color = GROUP_COLORS.get(group_id, "#0f766e")
    wf = WIREFRAMES.get(mid, '<div class="shell"><div class="shell-main"><div class="wf-area">UI</div></div></div>')
    steps = "".join(f"<li>{esc(s)}</li>" for s in m.get("steps", []))
    nl = m.get("nl") or []
    cmds = m.get("commands") or []
    nl_html = ""
    if nl or cmds:
        items = [f"<li>{esc(x)}</li>" for x in nl]
        items += [f"<li><code>{esc(x)}</code></li>" for x in cmds]
        nl_html = f'<div class="box box-nl"><h4>💬 Chat / commandes</h4><ul class="cmd-list">{"".join(items)}</ul></div>'

    return f"""
<article class="page page-module" id="{esc(mid)}">
  <header class="module-top">
    <div class="icon-wrap">{m['icon']}</div>
    <div class="meta">
      <span class="group-badge" style="background:{color}">{esc(group_title)}</span>
      <h3>{esc(m['title'])}</h3>
      <div class="file">{esc(m.get('file', ''))}</div>
      <p class="purpose">{esc(m.get('purpose', ''))}</p>
    </div>
  </header>
  <div class="module-body">
    <div class="col-tuto">
      <div class="box box-tuto"><h4>📋 Tutoriel</h4><ol class="steps">{steps}</ol></div>
      <div class="box box-result"><h4>✅ Résultat attendu</h4><p>{esc(m.get('expected', ''))}</p></div>
      {nl_html}
    </div>
    <div class="col-wire">
      <div class="wire-label">Aperçu interface</div>
      {wf}
    </div>
  </div>
  {render_trust_section(mid, m, trust_map)}
</article>"""


def render_cover(intro: dict, version: str) -> str:
    return f"""
<section class="page page-cover">
  <div class="cover-inner">
    <div class="cover-brand">
      <div class="cover-logo">🧊</div>
      <div>
        <div class="cover-brand-text">Gaia-OS</div>
        <div class="cover-brand-sub">Compagnon IA local · PyQt6 native</div>
      </div>
    </div>
    <div class="cover-hero">
      <h1>{esc(intro['title'])}</h1>
      <p class="sub">{esc(intro['subtitle'])}</p>
    </div>
    <div class="cover-kpis">
      <div class="kpi"><strong>21</strong><span>Modules</span></div>
      <div class="kpi"><strong>Trust=0</strong><span>Sécurité</span></div>
      <div class="kpi"><strong>100%</strong><span>Français</span></div>
      <div class="kpi"><strong>Offline</strong><span>First</span></div>
    </div>
    <div class="cover-footer">
      <div>
        <span class="cover-version">v{esc(version)}</span><br>
        <span style="margin-top:0.4rem;display:inline-block">Document de présentation · Format A4</span>
      </div>
      <div style="text-align:right">
        Gaia-Supervisor<br>
        github.com/Eliian3009/Gaia-Supervisor
      </div>
    </div>
  </div>
</section>"""


def render_toc(groups: list[dict], by_group: dict[str, list]) -> str:
    parts = ['<section class="page page-toc">', '<h2>Sommaire</h2>',
             '<p class="toc-sub">21 modules · 6 domaines fonctionnels</p>']
    for g in groups:
        gid = g["id"]
        mods = by_group.get(gid, [])
        if not mods:
            continue
        parts.append(f'<div class="toc-group"><div class="toc-group-title">{esc(g["title"])}</div><ul class="toc-items">')
        for m in mods:
            parts.append(
                f'<li><span class="toc-icon">{m["icon"]}</span>'
                f'<span class="toc-name">{esc(m["title"])}</span>'
                f'<span class="toc-dots"></span></li>'
            )
        parts.append('</ul></div>')
    parts.append('</section>')
    return "".join(parts)


def render_guide(intro: dict) -> str:
    return f"""
<section class="page page-guide">
  <h2>Guide d'utilisation</h2>
  <p class="guide-lead">{esc(intro['subtitle'])}</p>
  <div class="guide-grid">
    <div class="guide-block">
      <h3>Prérequis</h3>
      <ul>{''.join(f'<li>{esc(p)}</li>' for p in intro['prereqs'])}</ul>
    </div>
    <div class="guide-block">
      <h3>Légende des encadrés</h3>
      <div class="legend">
        <span class="tuto-l">📋 Tutoriel</span>
        <span class="res-l">✅ Résultat attendu</span>
        <span class="nl-l">💬 Langage courant</span>
        <span class="trust-l">🔒 Trust &amp; sécurité</span>
      </div>
    </div>
  </div>
  <div class="guide-block">
    <h3>Architecture interface — 3 colonnes</h3>
    <div class="shell shell-big">
      <div class="shell-side">Sidebar<br>21 apps<br>Thème<br>Autopilot</div>
      <div class="shell-main">Zone centrale — module actif</div>
      <div class="shell-preview">Aperçu<br>CPU/RAM<br>Wi-Fi</div>
    </div>
  </div>
</section>"""


def render_section_divider(num: int, gid: str, title: str, mods: list[dict]) -> str:
    color = GROUP_COLORS.get(gid, "#0f766e")
    chips = "".join(
        f'<div class="section-mod-chip"><span>{m["icon"]}</span>{esc(m["title"])}</div>'
        for m in mods
    )
    return f"""
<section class="page page-section" id="{esc(gid)}">
  <div class="section-band" style="background:{color}"></div>
  <div class="section-num">{num:02d}</div>
  <h2>{esc(title)}</h2>
  <p class="section-desc">{len(mods)} module{'s' if len(mods) != 1 else ''} — fiches détaillées ci-après</p>
  <div class="section-modules">{chips}</div>
</section>"""


def build() -> str:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    trust_map: dict[str, dict] = {}
    if TRUST_PATH.is_file():
        trust_map = json.loads(TRUST_PATH.read_text(encoding="utf-8"))
    intro = data["intro"]
    groups = data["groups"]
    group_titles = {g["id"]: g["title"] for g in groups}
    by_group: dict[str, list] = {}
    for m in data["modules"]:
        by_group.setdefault(m["group"], []).append(m)

    body_parts = [
        render_cover(intro, data["version"]),
        render_toc(groups, by_group),
        render_guide(intro),
    ]

    for i, g in enumerate(groups, 1):
        gid = g["id"]
        mods = by_group.get(gid, [])
        if not mods:
            continue
        body_parts.append(render_section_divider(i, gid, g["title"], mods))
        for m in mods:
            body_parts.append(render_module(m, trust_map, group_titles[gid], gid))

    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(intro['title'])}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <style>{CSS}</style>
</head>
<body>
{''.join(body_parts)}
<p class="screen-only-footer">Gaia-Opal v{esc(data['version'])} · Gaia-Supervisor · Document de présentation entreprise</p>
</body>
</html>"""


def main() -> None:
    html_out = build()
    OUT_PATH.write_text(html_out, encoding="utf-8")
    print(f"OK: {OUT_PATH} ({len(html_out)} bytes)")


if __name__ == "__main__":
    main()
