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
:root {
  --bg: #0a0e12; --panel: #141a20; --panel2: #1c2430; --line: #2a3548;
  --accent: #a8ffd0; --ink: #e0e4e8; --muted: #8896a8;
  --green: #5fd38a; --red: #cf6b5a; --gold: #d4a853; --blue: #3b82f6;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: 'Segoe UI', system-ui, sans-serif; background: var(--bg); color: var(--ink); line-height: 1.55; font-size: 11pt; }
header.cover { background: linear-gradient(135deg, var(--panel), var(--panel2)); border-bottom: 2px solid var(--accent); padding: 2rem 2.5rem; }
header.cover h1 { color: var(--accent); font-size: 1.75rem; font-weight: 600; }
header.cover .sub { color: var(--muted); margin-top: 0.4rem; font-size: 0.95rem; }
header.cover .version { display: inline-block; margin-top: 0.8rem; padding: 0.2rem 0.7rem; border: 1px solid var(--accent); border-radius: 20px; color: var(--accent); font-size: 0.75rem; }
main { max-width: 210mm; margin: 0 auto; padding: 1.5rem 2rem 3rem; }
h2.section { color: var(--accent); font-size: 1.25rem; margin: 2rem 0 1rem; padding: 0.5rem 0; border-bottom: 2px solid var(--line); page-break-after: avoid; }
h2.section:first-of-type { margin-top: 0; }
.intro-box { background: var(--panel); border: 1px solid var(--line); border-radius: 10px; padding: 1.2rem 1.4rem; margin-bottom: 1.5rem; page-break-inside: avoid; }
.intro-box h2 { color: var(--accent); font-size: 1.1rem; margin-bottom: 0.6rem; border: none; }
.intro-box ul { margin: 0.5rem 0 0 1.2rem; color: var(--muted); font-size: 0.9rem; }
.intro-box li { margin: 0.3rem 0; }
.legend { display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem; margin-top: 1rem; font-size: 0.82rem; }
.legend span { padding: 0.35rem 0.6rem; border-radius: 6px; border: 1px solid var(--line); }
.legend .tuto-l { border-left: 3px solid var(--blue); }
.legend .res-l { border-left: 3px solid var(--green); }
.legend .nl-l { border-left: 3px solid var(--gold); }
.legend .trust-l { border-left: 3px solid var(--red); }
.module-card { background: var(--panel); border: 1px solid var(--line); border-radius: 10px; margin-bottom: 1.5rem; overflow: hidden; page-break-inside: avoid; break-inside: avoid; }
.module-head { display: flex; align-items: flex-start; gap: 0.8rem; padding: 0.9rem 1.2rem; background: var(--panel2); border-bottom: 1px solid var(--line); }
.module-head .icon { font-size: 1.6rem; line-height: 1; }
.module-head h3 { font-size: 1.05rem; color: var(--ink); margin-bottom: 0.15rem; }
.module-head .file { font-size: 0.75rem; color: var(--muted); }
.module-head .purpose { font-size: 0.85rem; color: var(--muted); margin-top: 0.4rem; font-style: italic; }
.module-content { padding: 1rem 1.2rem 1.2rem; display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; }
@media (max-width: 800px) { .module-content { grid-template-columns: 1fr; } }
.col-tuto { display: flex; flex-direction: column; gap: 0.7rem; }
.col-wire { min-width: 0; }
.box { border-radius: 8px; padding: 0.75rem 0.9rem; font-size: 0.88rem; }
.box h4 { font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 0.45rem; font-weight: 600; }
.box-tuto { background: rgba(59,130,246,0.08); border: 1px solid rgba(59,130,246,0.35); }
.box-tuto h4 { color: var(--blue); }
.box-result { background: rgba(95,211,138,0.08); border: 1px solid rgba(95,211,138,0.35); }
.box-result h4 { color: var(--green); }
.box-nl { background: rgba(212,168,83,0.08); border: 1px solid rgba(212,168,83,0.35); }
.box-nl h4 { color: var(--gold); }
.box-trust { background: rgba(207,107,90,0.08); border: 1px solid rgba(207,107,90,0.35); }
.box-trust h4 { color: var(--red); }
.box-trust .trust-summary { margin-bottom: 0.55rem; color: var(--muted); }
.box-trust .trust-sub { font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.05em; color: var(--red); margin: 0.55rem 0 0.3rem; font-weight: 600; }
.trust-code { list-style: none; margin: 0; padding: 0; font-size: 0.8rem; }
.trust-code li { margin: 0.35rem 0; padding-left: 0.55rem; border-left: 2px solid rgba(207,107,90,0.45); color: var(--muted); }
.trust-code code { font-family: Consolas, monospace; font-size: 0.78rem; color: var(--ink); }
.trust-code .note { display: block; font-size: 0.76rem; margin-top: 0.1rem; }
.trust-alt { list-style: none; margin: 0; padding: 0; font-size: 0.8rem; }
.trust-alt li { margin: 0.4rem 0; padding: 0.35rem 0.45rem; background: rgba(0,0,0,0.15); border-radius: 5px; color: var(--muted); }
.trust-alt strong { color: var(--ink); font-size: 0.78rem; }
.trust-alt .how { display: block; margin-top: 0.15rem; }
.trust-alt code { font-family: Consolas, monospace; font-size: 0.75rem; color: var(--gold); }
.steps { list-style: none; counter-reset: step; }
.steps li { counter-increment: step; display: flex; gap: 0.6rem; margin: 0.45rem 0; align-items: flex-start; color: var(--muted); }
.steps li::before { content: counter(step); background: var(--accent); color: var(--bg); font-weight: 700; font-size: 0.7rem; min-width: 1.4rem; height: 1.4rem; border-radius: 50%; display: flex; align-items: center; justify-content: center; flex-shrink: 0; margin-top: 0.1rem; }
.cmd-list { list-style: none; font-family: Consolas, monospace; font-size: 0.8rem; color: var(--ink); }
.cmd-list li { padding: 0.15rem 0; }
.cmd-list li::before { content: '› '; color: var(--gold); }
.shell { background: #080c10; border: 1px solid var(--line); border-radius: 8px; overflow: hidden; font-size: 0.62rem; min-height: 120px; display: flex; }
.shell-main { flex: 1; padding: 8px; display: flex; flex-direction: column; gap: 4px; }
.wf-title { color: var(--accent); font-weight: 600; }
.wf-row { display: flex; gap: 3px; flex-wrap: wrap; align-items: center; }
.wf-btn { background: var(--panel2); border: 1px solid var(--line); border-radius: 3px; padding: 2px 6px; color: var(--muted); }
.wf-btn.primary { border-color: var(--accent); color: var(--accent); }
.wf-btn.danger { border-color: var(--red); color: var(--red); }
.wf-input { background: #0a0e14; border: 1px solid var(--line); border-radius: 3px; padding: 3px 6px; color: var(--muted); flex: 1; }
.wf-input.short { flex: 0 0 40px; }
.wf-area { background: #0a0e14; border: 1px solid var(--line); border-radius: 3px; min-height: 36px; padding: 4px; color: #556; font-family: monospace; font-size: 0.58rem; }
.wf-tabs { display: flex; gap: 2px; }
.wf-tab { padding: 2px 5px; background: var(--panel2); border: 1px solid var(--line); color: var(--muted); }
.wf-tab.on { border-color: var(--accent); color: var(--accent); }
.wf-list { background: #0a0e14; border: 1px solid var(--line); border-radius: 3px; padding: 3px; }
.wf-list-item { background: var(--panel2); padding: 2px 4px; margin-bottom: 2px; color: var(--muted); border-radius: 2px; }
.wf-list-item.sel { border-left: 2px solid var(--accent); }
.wf-combo { background: var(--panel2); border: 1px solid var(--line); padding: 2px 5px; color: var(--muted); }
.wf-cube { background: radial-gradient(ellipse, #1a2430, #080c10); border: 1px solid var(--line); border-radius: 4px; display: flex; align-items: center; justify-content: center; color: var(--muted); min-height: 70px; text-align: center; }
.wf-dock { display: flex; flex-direction: column; gap: 3px; flex: 1; }
.wf-chat { display: flex; flex-direction: column; gap: 3px; flex: 1; }
.wf-bubble { border-radius: 5px; padding: 3px 6px; font-size: 0.58rem; max-width: 85%; }
.wf-bubble.user { background: #292524; color: var(--blue); align-self: flex-end; }
.wf-bubble.agent { background: #171412; color: var(--accent); align-self: flex-start; }
.wf-status { color: var(--green); font-size: 0.58rem; }
.wf-warn { color: var(--gold); font-size: 0.58rem; }
.wf-split { display: flex; gap: 4px; flex: 1; }
.shell-overview { page-break-after: always; margin-bottom: 1.5rem; }
.shell-big { min-height: 200px; }
.shell-big .shell-side { width: 70px; background: #0e1218; border-right: 1px solid var(--line); padding: 8px; font-size: 0.5rem; color: var(--muted); }
.shell-big .shell-preview { width: 90px; background: #0e1218; border-left: 1px solid var(--line); padding: 8px; font-size: 0.5rem; color: var(--muted); }
.shell-big .shell-main { flex: 1; padding: 12px; display: flex; align-items: center; justify-content: center; color: var(--muted); border-right: 1px solid var(--line); }
footer { text-align: center; padding: 1.5rem; color: var(--muted); font-size: 0.8rem; border-top: 1px solid var(--line); margin-top: 2rem; }
@media print {
  body { background: #fff; color: #111; font-size: 10pt; }
  :root { --bg: #fff; --panel: #f8f9fa; --panel2: #eef1f4; --line: #ccc; --ink: #111; --muted: #444; --accent: #0d6b42; }
  header.cover { background: #f0f4f2; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  .module-card { box-shadow: none; page-break-inside: avoid; break-inside: avoid; }
  h2.section { page-break-before: auto; }
  .no-print { display: none; }
  a { color: var(--accent); text-decoration: none; }
}
@page { size: A4; margin: 14mm 12mm; }
"""


def esc(s: str) -> str:
    return html.escape(s)


def render_trust_box(mid: str, m: dict, trust_map: dict[str, dict]) -> str:
    td = trust_map.get(mid) or {}
    summary = td.get("summary") or m.get("trust") or ""
    parts = [f'<p class="trust-summary">{esc(summary)}</p>']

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
        parts.append(
            f'<div class="trust-sub">Code concerné</div>'
            f'<ul class="trust-code">{"".join(items)}</ul>'
        )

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
        parts.append(
            f'<div class="trust-sub">Alternatives (effet opposé)</div>'
            f'<ul class="trust-alt">{"".join(items)}</ul>'
        )

    return f'<div class="box box-trust"><h4>🔒 Trust / précautions</h4>{"".join(parts)}</div>'


def render_module(m: dict, trust_map: dict[str, dict]) -> str:
    mid = m["id"]
    wf = WIREFRAMES.get(mid, '<div class="shell"><div class="shell-main"><div class="wf-area">UI</div></div></div>')
    steps = "".join(f"<li>{esc(s)}</li>" for s in m.get("steps", []))
    nl = m.get("nl") or []
    cmds = m.get("commands") or []
    nl_html = ""
    if nl or cmds:
        items = [f"<li>{esc(x)}</li>" for x in nl]
        items += [f"<li><code>{esc(x)}</code></li>" for x in cmds]
        nl_html = f"""<div class="box box-nl"><h4>💬 Chat / commandes</h4><ul class="cmd-list">{''.join(items)}</ul></div>"""
    return f"""
<article class="module-card" id="{esc(mid)}">
  <div class="module-head">
    <span class="icon">{m['icon']}</span>
    <div>
      <h3>{esc(m['title'])}</h3>
      <div class="file">{esc(m.get('file', ''))}</div>
      <p class="purpose">{esc(m.get('purpose', ''))}</p>
    </div>
  </div>
  <div class="module-content">
    <div class="col-tuto">
      <div class="box box-tuto"><h4>📋 Tutoriel</h4><ol class="steps">{steps}</ol></div>
      <div class="box box-result"><h4>✅ Résultat attendu</h4><p>{esc(m.get('expected', ''))}</p></div>
      {nl_html}
      {render_trust_box(mid, m, trust_map)}
    </div>
    <div class="col-wire">
      <div style="font-size:0.72rem;color:var(--muted);margin-bottom:0.4rem">Aperçu interface</div>
      {wf}
    </div>
  </div>
</article>"""


def build() -> str:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    trust_map: dict[str, dict] = {}
    if TRUST_PATH.is_file():
        trust_map = json.loads(TRUST_PATH.read_text(encoding="utf-8"))
    intro = data["intro"]
    groups = {g["id"]: g["title"] for g in data["groups"]}
    by_group: dict[str, list] = {}
    for m in data["modules"]:
        by_group.setdefault(m["group"], []).append(m)

    body_parts = [f"""
<section class="intro-box shell-overview">
  <h2>Comment utiliser ce guide</h2>
  <p style="color:var(--muted);margin-bottom:0.8rem">{esc(intro['subtitle'])}</p>
  <p><strong>Prérequis :</strong></p>
  <ul>{''.join(f'<li>{esc(p)}</li>' for p in intro['prereqs'])}</ul>
  <div class="legend">
    <span class="tuto-l">📋 Tutoriel — étapes dans l'app</span>
    <span class="res-l">✅ Résultat attendu</span>
    <span class="nl-l">💬 Phrase Chat (langage courant)</span>
    <span class="trust-l">🔒 Trust — code + alternatives</span>
  </div>
  <div class="shell shell-big" style="margin-top:1rem">
    <div class="shell-side">Sidebar<br>21 apps<br>Thème<br>Autopilot</div>
    <div class="shell-main">Zone centrale — module actif</div>
    <div class="shell-preview">Aperçu<br>CPU/RAM<br>Wi-Fi</div>
  </div>
</section>"""]

    for gid, title in groups.items():
        mods = by_group.get(gid, [])
        if not mods:
            continue
        body_parts.append(f'<h2 class="section" id="{gid}">{esc(title)}</h2>')
        for m in mods:
            body_parts.append(render_module(m, trust_map))

    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <title>{esc(intro['title'])}</title>
  <style>{CSS}</style>
</head>
<body>
<header class="cover">
  <h1>🧊 {esc(intro['title'])}</h1>
  <p class="sub">{esc(intro['subtitle'])}</p>
  <span class="version">v{esc(data['version'])} · PDF A4</span>
</header>
<main>
{''.join(body_parts)}
</main>
<footer>Gaia-Opal v{esc(data['version'])} · Gaia-Supervisor · exports/Gaia-Opal-Interfaces-21-modules.pdf</footer>
</body>
</html>"""


def main() -> None:
    html_out = build()
    OUT_PATH.write_text(html_out, encoding="utf-8")
    print(f"OK: {OUT_PATH} ({len(html_out)} bytes)")


if __name__ == "__main__":
    main()
