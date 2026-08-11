"""Design system Gaia-Opal pour présentations HTML/PDF (style Impeccable).

Tokens alignés sur le thème PyQt6 « Gaia Crystal » — pas de purple gradient,
pas de glassmorphism, hiérarchie typographique nette.
"""
from __future__ import annotations

# ── Tokens (source unique) ──────────────────────────────────────────────
TOKENS = {
  "bg_app": "#0a0e12",
  "panel": "#141a20",
  "panel2": "#1c2430",
  "line": "#2a3548",
  "accent": "#5eead4",
  "accent_ink": "#0d9488",
  "accent_dark": "#115e59",
  "ink": "#0f172a",
  "ink_on_dark": "#e0e4e8",
  "muted": "#5b6b7c",
  "muted_on_dark": "#8896a8",
  "paper": "#ffffff",
  "paper_bg": "#f4f6f8",
  "line_light": "#e2e8f0",
  "success_bg": "#f0fdf9",
  "success_border": "#99f6e4",
  "success_ink": "#0f766e",
  "warn_bg": "#fffbeb",
  "warn_border": "#fcd34d",
  "warn_ink": "#92400e",
  "radius": "8px",
  "radius_lg": "12px",
  "font": "'Source Sans 3', 'Segoe UI', system-ui, sans-serif",
  "mono": "'JetBrains Mono', 'Cascadia Code', monospace",
}

FONT_IMPORT = (
  "@import url('https://fonts.googleapis.com/css2?"
  "family=JetBrains+Mono:wght@400;500&family=Source+Sans+3:wght@400;500;600;700&display=swap');"
)

PRINT_RULES = r"""
html, body {
  background: #0a0e12 !important;
  color: #e0e4e8 !important;
}
.page, .page-body, .page-cover, .page-tuto, .page-module, .page-toc, .page-guide, .page-section {
  background: #0a0e12 !important;
  color: #e0e4e8 !important;
}
@media print {
  html, body { background: #0a0e12 !important; }
  .page, .page-body, .page-cover, .page-tuto, .page-module, .page-toc, .page-guide, .page-section {
    background: #0a0e12 !important;
    box-shadow: none !important;
    margin: 0;
    max-width: none;
  }
  * { -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }
}
@page { size: A4; margin: 0; }
"""


def css_root_pdf() -> str:
    """Tokens PDF — thème sombre Gaia Crystal (aligné PyQt6)."""
    t = TOKENS
    return f"""
:root {{
  --bg: {t['bg_app']};
  --bg-page: {t['bg_app']};
  --paper: {t['panel2']};
  --panel: {t['panel']};
  --panel2: {t['panel2']};
  --surface: {t['panel2']};
  --line: {t['line']};
  --line-soft: {t['line']};
  --ink: {t['ink_on_dark']};
  --muted: {t['muted_on_dark']};
  --accent: {t['accent']};
  --accent-dark: {t['accent']};
  --accent-ink: {t['accent_ink']};
  --accent-light: rgba(94, 234, 212, 0.35);
  --accent-soft: rgba(94, 234, 212, 0.12);
  --blue: #93c5fd;
  --green: #5fd38a;
  --gold: #d4a853;
  --red: #cf6b5a;
  --success-bg: rgba(15, 41, 34, 0.92);
  --success-border: {t['accent_ink']};
  --success-ink: {t['accent']};
  --warn-bg: rgba(212, 168, 83, 0.1);
  --warn-border: #d4a853;
  --warn-ink: #fcd34d;
  --radius: {t['radius']};
  --radius-sm: 6px;
  --radius-lg: {t['radius_lg']};
  --shadow: 0 4px 24px rgba(0, 0, 0, 0.45);
}}
"""


def css_base_pdf() -> str:
    t = TOKENS
    return f"""
{FONT_IMPORT}
{css_root_pdf()}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
  font-family: {t['font']};
  background: {t['bg_app']} !important;
  color: {t['ink_on_dark']};
  font-size: 10pt;
  line-height: 1.5;
  -webkit-font-smoothing: antialiased;
}}
.page {{
  background: {t['bg_app']} !important;
  color: {t['ink_on_dark']};
  max-width: 210mm;
  margin: 0 auto 1rem;
  page-break-after: always;
  overflow: hidden;
  box-shadow: var(--shadow);
}}
.page-body {{ padding: 16mm 18mm; min-height: 277mm; }}
h2 {{
  color: var(--accent);
  font-size: 1.25rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  margin-bottom: 0.4rem;
  padding-bottom: 0.35rem;
  border-bottom: 2px solid var(--line);
}}
h3 {{ color: var(--ink); }}
.lead {{ color: var(--muted); margin-bottom: 0.85rem; line-height: 1.55; max-width: 42em; }}
.lead strong {{ color: var(--ink); }}
code {{
  font-family: {t['mono']};
  background: var(--panel2);
  color: var(--accent);
  padding: 0.1rem 0.35rem;
  border-radius: 4px;
  font-size: 0.85em;
  border: 1px solid var(--line);
}}
table {{ width: 100%; border-collapse: collapse; font-size: 0.82rem; margin: 0.5rem 0; }}
th, td {{ border: 1px solid var(--line); padding: 0.4rem 0.5rem; text-align: left; vertical-align: top; }}
th {{ background: var(--panel); color: var(--accent); font-weight: 600; }}
td {{ color: var(--muted); }}
"""


def css_cover_pdf() -> str:
    t = TOKENS
    return f"""
.page-cover {{
  min-height: 277mm;
  background: {t['bg_app']};
  color: #fff;
  padding: 22mm 20mm;
  display: flex;
  flex-direction: column;
  position: relative;
}}
.page-cover::after {{
  content: '';
  position: absolute;
  top: 0; right: 0;
  width: 45%; height: 100%;
  background: linear-gradient(90deg, transparent, rgba(94, 234, 212, 0.08));
  pointer-events: none;
}}
.page-cover::before {{
  content: '';
  position: absolute;
  inset: 0;
  background:
    radial-gradient(ellipse 70% 50% at 100% 0%, rgba(94,234,212,0.12), transparent 55%),
    radial-gradient(ellipse 50% 40% at 0% 100%, rgba(13,148,136,0.15), transparent 50%);
  pointer-events: none;
}}
.page-cover > * {{ position: relative; z-index: 1; }}
.page-cover .tag {{
  font-size: 0.68rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.14em;
  color: {t['accent']};
}}
.page-cover h1 {{
  font-size: 2rem;
  font-weight: 700;
  letter-spacing: -0.03em;
  line-height: 1.12;
  margin: 1.25rem 0 0.65rem;
}}
.page-cover .sub {{
  font-size: 1rem;
  opacity: 0.92;
  max-width: 34em;
  line-height: 1.55;
  font-weight: 400;
}}
.kpis, .cover-kpis, .steps-preview {{
  display: grid;
  gap: 0.55rem;
  margin-top: 1.75rem;
}}
.kpis, .steps-preview {{ grid-template-columns: repeat(3, 1fr); }}
.cover-kpis {{ grid-template-columns: repeat(4, 1fr); }}
.kpi, .sp {{
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.18);
  border-radius: var(--radius);
  padding: 0.7rem 0.75rem;
  text-align: center;
}}
.kpi strong, .sp strong {{ display: block; font-size: 1.15rem; font-weight: 700; }}
.kpi span, .sp {{ font-size: 0.65rem; opacity: 0.85; text-transform: uppercase; letter-spacing: 0.06em; }}
"""


def css_components_pdf() -> str:
    return """
.compare { display: grid; grid-template-columns: 1fr 1fr; gap: 0.85rem; margin: 1rem 0; }
.card {
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
  padding: 0.9rem 1rem;
  background: var(--panel2);
}
.card h3 {
  font-size: 0.78rem;
  color: var(--accent);
  margin-bottom: 0.45rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  font-weight: 600;
}
.card ul { margin-left: 1.1rem; color: var(--muted); font-size: 0.86rem; }
.card li { margin: 0.22rem 0; }
.phrase, .phrases .phrase {
  background: var(--panel2);
  border: 1px solid var(--line);
  border-left: 3px solid var(--accent);
  border-radius: var(--radius);
  padding: 0.38rem 0.55rem;
  font-size: 0.8rem;
  color: var(--ink);
}
.phrases { display: grid; grid-template-columns: 1fr 1fr; gap: 0.4rem; }
.result {
  background: var(--success-bg);
  border: 1px solid var(--success-border);
  border-radius: var(--radius);
  padding: 0.45rem 0.65rem;
  font-size: 0.82rem;
  color: var(--success-ink);
  margin: 0.45rem 0;
}
.tip {
  background: var(--warn-bg);
  border: 1px solid var(--warn-border);
  border-left-width: 3px;
  border-radius: var(--radius);
  padding: 0.42rem 0.62rem;
  font-size: 0.82rem;
  color: var(--warn-ink);
  margin: 0.45rem 0;
}
.flow { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.65rem; margin: 1rem 0; }
.step {
  text-align: center;
  padding: 0.7rem;
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
  background: var(--panel2);
}
.step .num {
  width: 28px; height: 28px;
  background: var(--accent-ink);
  color: #fff;
  border-radius: 50%;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 0.82rem;
  margin-bottom: 0.35rem;
}
.step p { font-size: 0.8rem; color: var(--muted); }
.figure { margin: 0.55rem 0 0.75rem; text-align: center; }
.figure img {
  width: 100%;
  max-height: 105mm;
  object-fit: contain;
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow);
}
.figure figcaption { font-size: 0.72rem; color: var(--muted); margin-top: 0.3rem; }
.footer-note { margin-top: 1rem; font-size: 0.72rem; color: var(--muted); text-align: center; }
ol.steps { margin: 0.45rem 0 0.7rem 1.2rem; }
ol.steps > li { margin: 0.32rem 0; }
ol.steps > li::marker { color: var(--accent); font-weight: 700; }
.bubble-legend { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.35rem; }
.bl { border-radius: var(--radius); padding: 0.35rem 0.5rem; font-size: 0.72rem; text-align: center; border: 1px solid var(--line); }
.bl-user { background: #1e3a5f; color: #93c5fd; border-color: #334155; }
.bl-thought { background: var(--panel2); color: var(--muted); }
.bl-agent { background: var(--success-bg); color: var(--success-ink); border-color: var(--accent-ink); }
"""


def css_wireframe_app() -> str:
    """Wireframes sombres — alignés sur l'UI PyQt6 novice."""
    t = TOKENS
    return f"""
.wf-novice {{
  display: grid;
  grid-template-columns: 1.4fr 0.9fr;
  gap: 0;
  border: 1px solid {t['line']};
  border-radius: {t['radius_lg']};
  overflow: hidden;
  min-height: 200px;
  background: {t['bg_app']};
  font-size: 0.62rem;
}}
.wf-chat {{ padding: 10px; display: flex; flex-direction: column; gap: 6px; border-right: 1px solid {t['line']}; }}
.wf-head {{ display: flex; justify-content: space-between; align-items: center; color: {t['accent']}; font-weight: 700; font-size: 0.7rem; padding-bottom: 6px; border-bottom: 1px solid {t['line']}; }}
.bubble {{ border-radius: {t['radius']}; padding: 6px 8px; max-width: 85%; font-size: 0.58rem; line-height: 1.4; }}
.b-user {{ background: #1e3a5f; color: #93c5fd; align-self: flex-end; margin-left: auto; }}
.b-thought {{ background: {t['panel2']}; color: {t['muted_on_dark']}; border-left: 2px solid #64748b; }}
.b-agent {{ background: #0f2922; color: {t['accent']}; border: 1px solid {t['accent_ink']}; }}
.wf-media {{ padding: 8px; background: {t['panel']}; display: flex; flex-direction: column; gap: 4px; }}
.wf-preview {{ flex: 1; background: {t['bg_app']}; border: 1px solid {t['line']}; border-radius: {t['radius']}; display: flex; align-items: center; justify-content: center; color: {t['muted_on_dark']}; min-height: 80px; }}
.wf-expert {{ display: grid; grid-template-columns: 140px 1fr; border: 1px solid {t['line']}; border-radius: {t['radius_lg']}; overflow: hidden; min-height: 220px; background: {t['bg_app']}; font-size: 0.58rem; }}
.wf-side {{ background: {t['panel']}; border-right: 1px solid {t['line']}; padding: 8px 6px; }}
.wf-grp {{ color: {t['muted_on_dark']}; font-size: 0.48rem; font-weight: 700; text-transform: uppercase; margin: 6px 0 2px; }}
.wf-nav {{ background: {t['panel2']}; color: {t['muted_on_dark']}; padding: 3px 5px; margin: 2px 0; border-radius: 4px; font-size: 0.52rem; }}
.wf-nav.on {{ border-left: 2px solid {t['accent']}; color: {t['accent']}; }}
.chip {{ background: {t['panel2']}; color: {t['muted_on_dark']}; border: 1px solid {t['line']}; border-radius: 12px; padding: 2px 6px; font-size: 0.52rem; }}
.wf-send {{ background: {t['accent_ink']}; color: #fff; border-radius: 4px; padding: 4px 8px; font-weight: 600; }}
"""


def css_tuto_friendly() -> str:
    """Composants tutoriel friendly — PDF pas à pas."""
    t = TOKENS
    return f"""
/* ── Tutoriel friendly — thème sombre Gaia Crystal ── */
.page-tuto {{
  padding: 14mm 16mm;
  min-height: 277mm;
  display: flex;
  flex-direction: column;
  background: {t['bg_app']};
  color: {t['ink_on_dark']};
  position: relative;
}}
.page-tuto::before {{
  content: '';
  position: absolute;
  inset: 0;
  background:
    radial-gradient(ellipse 55% 40% at 100% 0%, rgba(94,234,212,0.07), transparent 50%),
    radial-gradient(ellipse 45% 35% at 0% 100%, rgba(13,148,136,0.1), transparent 45%);
  pointer-events: none;
}}
.page-tuto > * {{ position: relative; z-index: 1; }}
.page-tuto h2 {{ margin-bottom: 0.25rem; color: {t['accent']}; border-bottom-color: {t['line']}; }}
.page-tuto h3 {{ color: {t['ink_on_dark']}; }}
.eyebrow {{
  font-size: 0.65rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  color: var(--accent);
  margin-bottom: 0.2rem;
}}
.hero-cover {{
  min-height: 277mm;
  background: {t['bg_app']};
  color: #fff;
  padding: 18mm 18mm 16mm;
  display: flex;
  flex-direction: column;
  position: relative;
}}
.hero-cover::before {{
  content: '';
  position: absolute;
  inset: 0;
  background:
    radial-gradient(ellipse 70% 50% at 100% 0%, rgba(94,234,212,0.14), transparent 55%),
    radial-gradient(ellipse 50% 40% at 0% 100%, rgba(13,148,136,0.2), transparent 50%);
  pointer-events: none;
}}
.hero-cover > * {{ position: relative; z-index: 1; }}
.hero-brand {{ display: flex; align-items: center; gap: 0.65rem; margin-bottom: 1.5rem; }}
.hero-logo {{
  width: 48px; height: 48px;
  background: rgba(94,234,212,0.15);
  border: 1px solid rgba(94,234,212,0.35);
  border-radius: 12px;
  display: flex; align-items: center; justify-content: center;
  font-size: 1.5rem;
}}
.hero-brand span {{ font-size: 0.8rem; font-weight: 600; color: {t['accent']}; letter-spacing: 0.06em; text-transform: uppercase; }}
.hero-cover h1 {{
  font-size: 2.35rem;
  font-weight: 700;
  letter-spacing: -0.03em;
  line-height: 1.08;
  margin-bottom: 0.75rem;
  max-width: 11em;
}}
.hero-cover .hero-sub {{
  font-size: 1.05rem;
  color: {t['muted_on_dark']};
  line-height: 1.55;
  max-width: 28em;
  margin-bottom: 1.5rem;
}}
.hero-pills {{ display: flex; flex-wrap: wrap; gap: 0.4rem; margin-bottom: auto; }}
.pill {{
  background: {t['panel2']};
  border: 1px solid {t['line']};
  color: {t['ink_on_dark']};
  border-radius: 999px;
  padding: 0.35rem 0.75rem;
  font-size: 0.78rem;
  font-weight: 500;
}}
.pill.accent {{ border-color: {t['accent_ink']}; color: {t['accent']}; background: rgba(13,148,136,0.15); }}
.hero-footer {{ display: flex; justify-content: space-between; align-items: flex-end; font-size: 0.72rem; color: {t['muted_on_dark']}; padding-top: 1rem; border-top: 1px solid {t['line']}; }}
.journey {{
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 0.45rem;
  margin: 1rem 0;
}}
.journey-item {{
  text-align: center;
  padding: 0.65rem 0.4rem;
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
  background: var(--panel2);
}}
.journey-item .ji-num {{
  width: 26px; height: 26px;
  background: var(--accent-ink);
  color: #fff;
  border-radius: 50%;
  display: inline-flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 0.75rem;
  margin-bottom: 0.3rem;
}}
.journey-item .ji-icon {{ font-size: 1.1rem; display: block; margin-bottom: 0.15rem; }}
.journey-item strong {{ display: block; font-size: 0.72rem; color: var(--ink); margin-bottom: 0.1rem; }}
.journey-item span {{ font-size: 0.62rem; color: var(--muted); line-height: 1.3; }}
.split {{
  display: grid;
  grid-template-columns: 1.15fr 0.85fr;
  gap: 0.85rem;
  align-items: start;
  flex: 1;
}}
.split-wide {{ grid-template-columns: 1fr 1fr; }}
.shot-frame {{
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
  overflow: hidden;
  background: {t['bg_app']};
  box-shadow: var(--shadow);
}}
.shot-frame img {{ width: 100%; display: block; }}
.shot-caption {{
  padding: 0.4rem 0.55rem;
  font-size: 0.68rem;
  color: var(--muted);
  background: var(--panel);
  border-top: 1px solid var(--line);
}}
.step-cards {{ display: flex; flex-direction: column; gap: 0.45rem; }}
.step-card {{
  display: flex;
  gap: 0.55rem;
  align-items: flex-start;
  padding: 0.55rem 0.65rem;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--panel2);
}}
.step-card .sc-num {{
  flex-shrink: 0;
  width: 24px; height: 24px;
  background: rgba(94, 234, 212, 0.15);
  color: var(--accent);
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 0.72rem;
}}
.step-card strong {{ display: block; font-size: 0.82rem; color: var(--ink); margin-bottom: 0.1rem; }}
.step-card p {{ font-size: 0.75rem; color: var(--muted); line-height: 1.4; margin: 0; }}
.say-box {{
  margin-top: 0.5rem;
  padding: 0.55rem 0.7rem;
  border-radius: var(--radius);
  background: var(--panel);
  border: 1px dashed var(--accent);
}}
.say-box .say-label {{
  font-size: 0.62rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--accent);
  margin-bottom: 0.25rem;
}}
.say-box p {{ font-size: 0.82rem; color: var(--ink); font-style: normal; margin: 0; }}
.chips-friendly {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.4rem;
  margin: 0.5rem 0;
}}
.chip-f {{
  padding: 0.45rem 0.6rem;
  border-radius: var(--radius);
  background: var(--panel2);
  border: 1px solid var(--line);
  border-left: 3px solid var(--accent);
  font-size: 0.78rem;
  color: var(--ink);
  line-height: 1.35;
}}
.chip-f em {{ color: var(--accent); font-style: normal; font-weight: 600; }}
.mode-compare {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.65rem;
  margin: 0.65rem 0;
}}
.mode-box {{
  border-radius: var(--radius-lg);
  padding: 0.75rem;
  border: 1px solid var(--line);
}}
.mode-box.simple {{ background: {t['bg_app']}; color: #fff; border-color: {t['line']}; }}
.mode-box.simple h3 {{ color: {t['accent']}; font-size: 0.85rem; margin-bottom: 0.35rem; }}
.mode-box.simple li {{ color: {t['muted_on_dark']}; font-size: 0.75rem; margin: 0.2rem 0 0.2rem 1rem; }}
.mode-box.expert {{ background: var(--panel2); border-color: var(--line); }}
.mode-box.expert h3 {{ color: var(--accent); font-size: 0.85rem; margin-bottom: 0.35rem; }}
.mode-box.expert li {{ color: var(--muted); font-size: 0.75rem; margin: 0.2rem 0 0.2rem 1rem; }}
.help-item {{
  padding: 0.5rem 0.6rem;
  border-radius: var(--radius);
  border: 1px solid var(--line);
  background: var(--panel2);
}}
.help-item strong {{ display: block; font-size: 0.78rem; color: var(--ink); margin-bottom: 0.15rem; }}
.help-item span {{ font-size: 0.72rem; color: var(--muted); }}
.recap-row {{
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 0.35rem;
  margin: 0.65rem 0;
}}
.recap-cell {{
  text-align: center;
  padding: 0.45rem 0.3rem;
  border-radius: var(--radius);
  background: rgba(94, 234, 212, 0.1);
  border: 1px solid rgba(94, 234, 212, 0.2);
  font-size: 0.62rem;
  color: var(--accent);
  font-weight: 600;
  line-height: 1.3;
}}
.page-end strong {{ display: block; font-size: 0.95rem; color: var(--accent); margin-bottom: 0.25rem; }}
.page-end span {{ font-size: 0.75rem; color: var(--muted); }}

/* ── Cartographie modules & outils ── */
.stat-band {{
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 0.45rem;
  margin: 1rem 0 0.75rem;
}}
.page-end {{
  margin-top: auto;
  text-align: center;
  padding: 1rem;
  border-top: 1px solid var(--line);
}}
.help-grid {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.45rem;
}}
.stat-box {{
  text-align: center;
  padding: 0.55rem 0.4rem;
  border-radius: var(--radius-lg);
  border: 1px solid var(--line);
  background: var(--panel2);
}}
.stat-box strong {{ display: block; font-size: 1.35rem; color: var(--accent); font-weight: 700; line-height: 1.1; }}
.stat-box span {{ font-size: 0.62rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.06em; }}
.layout-map {{
  display: grid;
  grid-template-columns: 1.5fr 0.75fr 0.55fr;
  gap: 0.5rem;
  margin: 0.65rem 0;
  min-height: 118mm;
}}
.layout-zone {{
  border-radius: var(--radius-lg);
  border: 1px solid var(--line);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}}
.layout-zone .lz-head {{
  padding: 0.45rem 0.6rem;
  font-size: 0.68rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  border-bottom: 1px solid var(--line);
}}
.layout-zone.chat {{ background: {t['bg_app']}; color: #fff; }}
.layout-zone.chat .lz-head {{ background: {t['panel']}; color: {t['accent']}; border-color: {t['line']}; }}
.layout-zone.media {{ background: {t['panel']}; }}
.layout-zone.media .lz-head {{ background: var(--panel); color: var(--accent); }}
.layout-zone.side {{ background: var(--panel); }}
.layout-zone.side .lz-head {{ background: rgba(94, 234, 212, 0.1); color: var(--accent); }}
.layout-zone.side .lz-item {{ background: var(--panel2); border: 1px solid var(--line); }}
.layout-zone .lz-body {{ padding: 0.55rem; flex: 1; font-size: 0.72rem; color: var(--muted); line-height: 1.45; }}
.layout-zone.chat .lz-body {{ color: {t['muted_on_dark']}; }}
.lz-item {{
  display: flex;
  align-items: center;
  gap: 0.35rem;
  padding: 0.28rem 0.35rem;
  margin: 0.15rem 0;
  border-radius: 6px;
  background: rgba(255,255,255,0.04);
  font-size: 0.68rem;
}}
.lz-item em {{ font-style: normal; color: var(--accent); font-weight: 600; }}
.mod-matrix {{
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 0.4rem;
  margin: 0.55rem 0;
}}
.mod-col {{
  border-radius: var(--radius-lg);
  border: 1px solid var(--line);
  overflow: hidden;
  background: var(--panel);
  display: flex;
  flex-direction: column;
}}
.mod-col-head {{
  padding: 0.42rem 0.45rem;
  font-size: 0.58rem;
  font-weight: 700;
  text-align: center;
  line-height: 1.25;
  border-bottom: 1px solid var(--line);
  background: rgba(94, 234, 212, 0.1);
  color: var(--accent);
  min-height: 2.4em;
  display: flex;
  align-items: center;
  justify-content: center;
}}
.mod-col:nth-child(1) .mod-col-head {{ background: rgba(5, 150, 105, 0.2); color: #5eead4; }}
.mod-col:nth-child(2) .mod-col-head {{ background: rgba(59, 130, 246, 0.15); color: #93c5fd; }}
.mod-col:nth-child(3) .mod-col-head {{ background: rgba(234, 88, 12, 0.15); color: #fdba74; }}
.mod-col:nth-child(4) .mod-col-head {{ background: rgba(139, 92, 246, 0.15); color: #c4b5fd; }}
.mod-col:nth-child(5) .mod-col-head {{ background: rgba(148, 163, 184, 0.12); color: #cbd5e1; }}
.mod-tile {{
  padding: 0.38rem 0.42rem;
  border-bottom: 1px solid var(--line);
  flex: 1;
}}
.mod-tile:last-child {{ border-bottom: none; }}
.mod-tile .mt-top {{ display: flex; align-items: center; gap: 0.3rem; margin-bottom: 0.12rem; }}
.mod-tile .mt-icon {{ font-size: 0.95rem; line-height: 1; }}
.mod-tile .mt-name {{ font-size: 0.72rem; font-weight: 700; color: var(--ink); }}
.mod-tile .mt-desc {{ font-size: 0.6rem; color: var(--muted); line-height: 1.35; margin-bottom: 0.2rem; }}
.mod-tile .mt-nl {{
  font-size: 0.58rem;
  color: var(--accent);
  background: rgba(94, 234, 212, 0.1);
  border: 1px solid rgba(94, 234, 212, 0.15);
  border-radius: 4px;
  padding: 0.15rem 0.3rem;
  display: inline-block;
  line-height: 1.3;
}}
.mod-banner {{
  display: flex;
  align-items: center;
  gap: 0.65rem;
  padding: 0.55rem 0.7rem;
  border-radius: var(--radius-lg);
  border: 1px solid {t['line']};
  background: {t['bg_app']};
  color: #fff;
  margin-bottom: 0.55rem;
}}
.mod-banner .mb-icon {{ font-size: 1.6rem; }}
.mod-banner strong {{ display: block; font-size: 0.85rem; color: {t['accent']}; }}
.mod-banner span {{ font-size: 0.72rem; color: {t['muted_on_dark']}; }}
.group-pair {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.55rem;
  flex: 1;
}}
.group-panel {{
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}}
.group-panel .gp-head {{
  padding: 0.45rem 0.55rem;
  font-size: 0.72rem;
  font-weight: 700;
  border-bottom: 1px solid var(--line);
  background: var(--panel2);
  color: var(--accent);
}}
.group-panel .gp-body {{ padding: 0.4rem; display: flex; flex-direction: column; gap: 0.35rem; flex: 1; background: var(--panel); }}
.tool-row {{
  display: grid;
  grid-template-columns: 28px 1fr auto;
  gap: 0.4rem;
  align-items: start;
  padding: 0.4rem 0.45rem;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--panel2);
}}
.tool-row .tr-icon {{ font-size: 1rem; text-align: center; }}
.tool-row .tr-body strong {{ display: block; font-size: 0.76rem; color: var(--ink); }}
.tool-row .tr-body p {{ font-size: 0.66rem; color: var(--muted); margin: 0; line-height: 1.35; }}
.tool-row .tr-nl {{
  font-size: 0.58rem;
  color: var(--accent);
  background: rgba(94, 234, 212, 0.1);
  border: 1px solid rgba(94, 234, 212, 0.15);
  border-radius: 4px;
  padding: 0.2rem 0.35rem;
  white-space: nowrap;
  align-self: center;
}}
.launcher {{
  padding: 0.45rem 0.55rem;
  border-radius: var(--radius);
  border: 1px solid var(--line);
  background: var(--panel2);
  font-size: 0.72rem;
  color: var(--muted);
}}
.launcher strong {{ color: var(--ink); }}
.launcher code {{ font-size: 0.68rem; color: var(--accent); font-family: {t['mono']}; }}
.tools-cat {{
  font-size: 0.65rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  color: var(--accent);
  margin: 0.55rem 0 0.35rem;
}}
.launcher-grid {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.4rem;
  margin-top: 0.45rem;
}}
.recap-row.cols-6 {{ grid-template-columns: repeat(6, 1fr); }}
"""


def css_audience_slides() -> str:
    """Slides présentation Famille / Entreprise."""
    t = TOKENS
    return f"""
/* ── Présentations audience ── */
.slide {{
  padding: 12mm 14mm;
  min-height: 277mm;
  display: flex;
  flex-direction: column;
  background: {t['bg_app']} !important;
  color: {t['ink_on_dark']};
  position: relative;
}}
.slide::before {{
  content: '';
  position: absolute;
  inset: 0;
  background:
    radial-gradient(ellipse 50% 40% at 100% 0%, rgba(94,234,212,0.06), transparent 50%),
    radial-gradient(ellipse 40% 35% at 0% 100%, rgba(13,148,136,0.08), transparent 45%);
  pointer-events: none;
}}
.slide > * {{ position: relative; z-index: 1; }}
.slide-cover {{
  min-height: 277mm;
  background: {t['bg_app']} !important;
  color: #fff;
  padding: 16mm 18mm;
  display: flex;
  flex-direction: column;
  position: relative;
}}
.slide-cover::before {{
  content: '';
  position: absolute;
  inset: 0;
  background:
    radial-gradient(ellipse 70% 50% at 100% 0%, rgba(94,234,212,0.14), transparent 55%),
    radial-gradient(ellipse 50% 40% at 0% 100%, rgba(13,148,136,0.2), transparent 50%);
  pointer-events: none;
}}
.slide-cover > * {{ position: relative; z-index: 1; }}
.slide-cover.family .aud-badge {{ border-color: #5fd38a; color: #5fd38a; background: rgba(95,211,138,0.1); }}
.slide-cover.enterprise .aud-badge {{ border-color: #93c5fd; color: #93c5fd; background: rgba(147,197,253,0.1); }}
.aud-badge {{
  display: inline-block;
  font-size: 0.68rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  padding: 0.3rem 0.7rem;
  border-radius: 999px;
  border: 1px solid {t['accent']};
  color: {t['accent']};
  background: rgba(94,234,212,0.1);
  margin-bottom: 1rem;
}}
.slide-cover h1 {{
  font-size: 2.4rem;
  font-weight: 700;
  letter-spacing: -0.03em;
  line-height: 1.08;
  margin-bottom: 0.75rem;
  color: #fff;
}}
.slide-cover .cover-sub {{
  font-size: 1.02rem;
  color: {t['muted_on_dark']};
  line-height: 1.55;
  max-width: 30em;
  margin-bottom: 1.5rem;
}}
.slide-cover .cover-pill {{
  display: inline-block;
  margin-top: auto;
  padding: 0.4rem 0.85rem;
  border-radius: 999px;
  border: 1px solid {t['line']};
  background: {t['panel2']};
  font-size: 0.78rem;
  color: {t['ink_on_dark']};
}}
.slide-cover .cover-foot {{
  margin-top: 1rem;
  padding-top: 0.75rem;
  border-top: 1px solid {t['line']};
  font-size: 0.72rem;
  color: {t['muted_on_dark']};
  display: flex;
  justify-content: space-between;
}}
.slide h2 {{
  color: {t['accent']};
  font-size: 1.2rem;
  margin-bottom: 0.35rem;
  border-bottom: 2px solid {t['line']};
  padding-bottom: 0.3rem;
}}
.slide .slide-lead {{ color: {t['muted_on_dark']}; font-size: 0.88rem; margin-bottom: 0.65rem; line-height: 1.5; }}
.slide-eyebrow {{
  font-size: 0.62rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  color: {t['accent']};
  margin-bottom: 0.15rem;
}}
.slide-tag {{
  display: inline-block;
  font-size: 0.58rem;
  font-weight: 600;
  padding: 0.15rem 0.4rem;
  border-radius: 4px;
  background: {t['panel2']};
  border: 1px solid {t['line']};
  color: {t['muted_on_dark']};
  margin-bottom: 0.35rem;
}}
.grid-4 {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.45rem;
  margin: 0.55rem 0;
}}
.point-card {{
  padding: 0.55rem 0.65rem;
  border-radius: var(--radius);
  border: 1px solid var(--line);
  background: var(--panel2);
}}
.point-card .pc-icon {{ font-size: 1.1rem; margin-bottom: 0.2rem; }}
.point-card strong {{ display: block; font-size: 0.78rem; color: var(--ink); margin-bottom: 0.1rem; }}
.point-card span {{ font-size: 0.68rem; color: var(--muted); line-height: 1.35; }}
.bullet-list {{
  margin: 0.4rem 0 0.55rem 1.1rem;
  font-size: 0.78rem;
  color: var(--muted);
}}
.bullet-list li {{ margin: 0.22rem 0; }}
.slide-module h2 .mod-icon {{ margin-right: 0.35rem; }}
.slide-module .mod-headline {{
  font-size: 0.82rem;
  color: var(--ink);
  margin-bottom: 0.55rem;
  font-weight: 500;
}}
.slide-grid-3 {{
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 0.45rem;
  flex: 1;
}}
.slide-box {{
  border-radius: var(--radius);
  border: 1px solid var(--line);
  padding: 0.5rem 0.55rem;
  background: var(--panel2);
  font-size: 0.72rem;
}}
.slide-box h4 {{
  font-size: 0.6rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  margin-bottom: 0.35rem;
}}
.slide-box.demo h4 {{ color: var(--blue); }}
.slide-box.can h4 {{ color: var(--green); }}
.slide-box.limit h4 {{ color: var(--gold); }}
.slide-box ol, .slide-box ul {{
  margin-left: 1rem;
  color: var(--muted);
  line-height: 1.4;
}}
.slide-box li {{ margin: 0.18rem 0; }}
.slide-phrase {{
  margin-top: 0.5rem;
  padding: 0.45rem 0.6rem;
  border-radius: var(--radius);
  background: rgba(94,234,212,0.08);
  border: 1px solid rgba(94,234,212,0.2);
  font-size: 0.78rem;
  color: {t['accent']};
}}
.trust-list {{
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
  margin: 0.5rem 0;
}}
.trust-item {{
  padding: 0.4rem 0.55rem;
  border-left: 3px solid {t['accent_ink']};
  background: var(--panel2);
  border-radius: 0 var(--radius) var(--radius) 0;
  font-size: 0.74rem;
  color: var(--muted);
}}
.map-compact {{
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 0.35rem;
  margin: 0.5rem 0;
}}
.map-chip {{
  text-align: center;
  padding: 0.35rem 0.25rem;
  border-radius: var(--radius);
  border: 1px solid var(--line);
  background: var(--panel);
  font-size: 0.58rem;
  color: var(--muted);
  line-height: 1.25;
}}
.map-chip strong {{ display: block; font-size: 0.85rem; margin-bottom: 0.1rem; }}
.slide-end {{
  margin-top: auto;
  text-align: center;
  padding: 1rem 0 0;
  border-top: 1px solid var(--line);
}}
.slide-end strong {{ display: block; color: var(--accent); font-size: 1rem; margin-bottom: 0.3rem; }}
.slide-end span {{ font-size: 0.75rem; color: var(--muted); }}
"""


def css_ergonomie_slides() -> str:
    """Slides comparaison ergonomique des 21 modules."""
    t = TOKENS
    return f"""
.slide-ergo .page-body {{ padding: 14mm 16mm; min-height: 277mm; }}
.ergo-cover .stat-band {{ margin-top: 1.5rem; }}
.ergo-intro-grid {{
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0.5rem;
  margin: 0.75rem 0;
}}
.ergo-principle {{
  padding: 0.55rem 0.65rem;
  border-radius: var(--radius);
  border: 1px solid var(--line);
  background: var(--panel);
  font-size: 0.72rem;
  color: var(--muted);
  line-height: 1.4;
}}
.ergo-principle strong {{ display: block; color: var(--accent); margin-bottom: 0.2rem; }}
.matrix-wrap {{ overflow: hidden; border-radius: var(--radius-lg); border: 1px solid var(--line); }}
.matrix-wrap table {{ margin: 0; font-size: 0.62rem; }}
.matrix-wrap th {{ padding: 0.35rem 0.4rem; font-size: 0.58rem; }}
.matrix-wrap td {{ padding: 0.3rem 0.4rem; }}
.matrix-wrap tr:nth-child(even) td {{ background: rgba(20,26,32,0.55); }}
.cpx-1 {{ color: var(--green); }}
.cpx-2 {{ color: #7dd3a8; }}
.cpx-3 {{ color: var(--gold); }}
.cpx-4 {{ color: #f0a060; }}
.cpx-5 {{ color: var(--red); }}
.tier-badge {{
  display: inline-block;
  padding: 0.15rem 0.45rem;
  border-radius: 999px;
  font-size: 0.58rem;
  border: 1px solid var(--line);
  background: var(--panel2);
  color: var(--muted);
  white-space: nowrap;
}}
.ergo-tier-head {{
  margin: 0.35rem 0 0.55rem;
  padding: 0.45rem 0.6rem;
  border-left: 3px solid {t['accent_ink']};
  background: rgba(94,234,212,0.06);
  border-radius: 0 var(--radius) var(--radius) 0;
  font-size: 0.78rem;
  color: var(--muted);
}}
.ergo-tier-head strong {{ color: var(--accent); }}
.ergo-duo {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.65rem;
  margin-top: 0.5rem;
}}
.ergo-card {{
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
  background: var(--panel);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}}
.ergo-card-head {{
  padding: 0.45rem 0.55rem 0.35rem;
  border-bottom: 1px solid var(--line);
}}
.ergo-card-head h3 {{
  font-size: 0.82rem;
  color: var(--accent);
  margin: 0;
  border: none;
  padding: 0;
}}
.ergo-card-head .meta {{
  font-size: 0.58rem;
  color: var(--muted);
  margin-top: 0.15rem;
}}
.ergo-shot {{
  width: 100%;
  height: 88px;
  object-fit: cover;
  object-position: top left;
  border-bottom: 1px solid var(--line);
  background: #0a0e12;
}}
.ergo-card-body {{
  padding: 0.45rem 0.55rem 0.55rem;
  flex: 1;
}}
.ergo-card-body p {{
  font-size: 0.66rem;
  color: var(--muted);
  line-height: 1.35;
  margin-bottom: 0.35rem;
}}
.ergo-actions {{
  display: flex;
  flex-wrap: wrap;
  gap: 0.25rem;
}}
.ergo-btn {{
  font-size: 0.56rem;
  padding: 0.15rem 0.4rem;
  border-radius: 999px;
  border: 1px solid rgba(94,234,212,0.35);
  background: rgba(94,234,212,0.08);
  color: {t['accent']};
}}
.ergo-chat {{
  font-size: 0.58rem;
  color: var(--muted);
  margin-top: 0.25rem;
  font-style: italic;
}}
.quick-bar-demo {{
  margin: 0.65rem 0;
  padding: 0.45rem 0.55rem;
  border-radius: var(--radius);
  border: 1px dashed var(--line);
  background: var(--panel2);
  font-size: 0.68rem;
  color: var(--muted);
}}
.quick-pills {{ display: flex; flex-wrap: wrap; gap: 0.25rem; margin-top: 0.35rem; }}
.quick-pill {{
  font-size: 0.58rem;
  padding: 0.12rem 0.45rem;
  border-radius: 12px;
  border: 1px solid var(--line);
  background: #141a20;
  color: #94a3b8;
}}
"""


def css_unifiee_slides() -> str:
    """Slides concepts UI unifiée — fusion équipes d'agents."""
    t = TOKENS
    return f"""
.concept-badge {{
  display: inline-block;
  font-size: 0.62rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  padding: 0.25rem 0.65rem;
  border-radius: 999px;
  border: 1px solid {t['accent']};
  color: {t['accent']};
  background: rgba(94,234,212,0.08);
  margin-bottom: 0.5rem;
}}
.concept-num {{
  font-size: 3.2rem;
  font-weight: 700;
  color: rgba(94,234,212,0.18);
  line-height: 1;
  margin-bottom: -0.5rem;
}}
.compare-grid {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.5rem;
  margin: 0.55rem 0;
}}
.compare-box {{
  padding: 0.5rem 0.6rem;
  border-radius: var(--radius);
  border: 1px solid var(--line);
  background: var(--panel2);
  font-size: 0.68rem;
  color: var(--muted);
}}
.compare-box h4 {{
  font-size: 0.58rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  margin-bottom: 0.3rem;
}}
.compare-box.before h4 {{ color: var(--red); }}
.compare-box.after h4 {{ color: var(--green); }}
.pros-cons {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.45rem;
  margin: 0.5rem 0;
}}
.pros, .cons {{
  padding: 0.45rem 0.55rem;
  border-radius: var(--radius);
  font-size: 0.68rem;
  color: var(--muted);
}}
.pros {{ border: 1px solid rgba(95,211,138,0.35); background: rgba(95,211,138,0.06); }}
.cons {{ border: 1px solid rgba(207,107,90,0.35); background: rgba(207,107,90,0.06); }}
.pros strong {{ color: var(--green); display: block; margin-bottom: 0.2rem; font-size: 0.6rem; text-transform: uppercase; }}
.cons strong {{ color: var(--red); display: block; margin-bottom: 0.2rem; font-size: 0.6rem; text-transform: uppercase; }}
.pros ul, .cons ul {{ margin-left: 0.9rem; }}
.pros li, .cons li {{ margin: 0.15rem 0; }}
.wf-unified {{
  border: 1px solid {t['line']};
  border-radius: {t['radius_lg']};
  overflow: hidden;
  background: {t['bg_app']};
  min-height: 180px;
  font-size: 0.55rem;
  margin: 0.5rem 0;
}}
.wf-top {{
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 8px;
  background: {t['panel']};
  border-bottom: 1px solid {t['line']};
  color: {t['accent']};
  font-weight: 700;
}}
.wf-body {{ display: flex; min-height: 150px; }}
.wf-rail {{
  width: 52px;
  background: {t['panel']};
  border-right: 1px solid {t['line']};
  padding: 6px 4px;
  display: flex;
  flex-direction: column;
  gap: 4px;
  align-items: center;
}}
.wf-rail .ico {{
  width: 36px;
  height: 36px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.85rem;
  background: {t['panel2']};
  border: 1px solid {t['line']};
  color: {t['muted_on_dark']};
}}
.wf-rail .ico.on {{
  border-color: {t['accent']};
  color: {t['accent']};
  background: rgba(94,234,212,0.1);
}}
.wf-main {{ flex: 1; padding: 8px; display: flex; flex-direction: column; gap: 6px; }}
.wf-search {{
  padding: 5px 8px;
  border-radius: 6px;
  border: 1px dashed {t['line']};
  color: {t['muted_on_dark']};
  font-size: 0.52rem;
}}
.wf-tiles {{
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 5px;
  flex: 1;
}}
.wf-tile {{
  border: 1px solid {t['line']};
  border-radius: 6px;
  background: {t['panel2']};
  padding: 6px;
  text-align: center;
  color: {t['muted_on_dark']};
}}
.wf-tile strong {{ display: block; color: {t['accent']}; font-size: 0.7rem; }}
.wf-bottom {{
  display: flex;
  justify-content: center;
  gap: 6px;
  padding: 5px;
  background: {t['panel']};
  border-top: 1px solid {t['line']};
}}
.wf-pill {{
  padding: 3px 8px;
  border-radius: 12px;
  border: 1px solid {t['line']};
  background: {t['panel2']};
  color: {t['muted_on_dark']};
  font-size: 0.5rem;
}}
.wf-pill.on {{ border-color: {t['accent']}; color: {t['accent']}; }}
.wf-chat-only {{
  display: flex;
  flex-direction: column;
  min-height: 170px;
}}
.wf-chat-only .wf-main {{ flex: 1; }}
.wf-tabs {{
  display: flex;
  gap: 0;
  background: {t['panel']};
  border-bottom: 1px solid {t['line']};
}}
.wf-tab {{
  flex: 1;
  text-align: center;
  padding: 6px 4px;
  font-size: 0.5rem;
  color: {t['muted_on_dark']};
  border-right: 1px solid {t['line']};
}}
.wf-tab.on {{ color: {t['accent']}; border-bottom: 2px solid {t['accent']}; }}
.wf-scroll {{
  padding: 6px;
  display: flex;
  flex-direction: column;
  gap: 5px;
}}
.wf-section {{
  border: 1px solid {t['line']};
  border-radius: 6px;
  background: {t['panel2']};
  padding: 5px 6px;
}}
.wf-section h5 {{
  font-size: 0.52rem;
  color: {t['accent']};
  margin-bottom: 3px;
}}
.wf-chips {{ display: flex; flex-wrap: wrap; gap: 3px; }}
.agent-fusion {{
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  margin: 0.45rem 0;
}}
.agent-chip {{
  font-size: 0.55rem;
  padding: 2px 6px;
  border-radius: 10px;
  border: 1px solid var(--line);
  background: var(--panel);
  color: var(--muted);
}}
.agent-chip.visible {{ border-color: {t['accent']}; color: {t['accent']}; }}
.agent-chip.hidden {{ opacity: 0.55; border-style: dashed; }}
.nav-matrix {{
  width: 100%;
  border-collapse: collapse;
  font-size: 0.6rem;
  margin: 0.45rem 0;
}}
.nav-matrix th, .nav-matrix td {{
  border: 1px solid var(--line);
  padding: 0.3rem 0.4rem;
  text-align: left;
}}
.nav-matrix th {{ background: var(--panel); color: var(--accent); font-size: 0.55rem; }}
"""


def css_unifiee_screen_bundle() -> str:
    """Styles écran lisibles — Orange Rouille, polices grandes, pas de format A4."""
    return """
* { box-sizing: border-box; margin: 0; padding: 0; }
:root {
  --bg: #120c08;
  --panel: #1e140e;
  --panel2: #2a1c14;
  --line: #6b4428;
  --accent: #f09040;
  --accent2: #ffc070;
  --ink: #faf0e4;
  --muted: #d4a882;
  --green: #7dd3a8;
  --red: #e08070;
  --radius: 10px;
}
html { scroll-behavior: smooth; }
body {
  font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
  background: var(--bg);
  color: var(--ink);
  font-size: 18px;
  line-height: 1.65;
  -webkit-font-smoothing: antialiased;
}
.top-bar {
  position: sticky; top: 0; z-index: 200;
  background: rgba(18,12,8,0.97);
  border-bottom: 2px solid var(--line);
  padding: 0.75rem 1.25rem;
  backdrop-filter: blur(8px);
}
.top-bar h1 { font-size: 1.15rem; color: var(--accent); font-weight: 700; }
.top-bar p { font-size: 0.85rem; color: var(--muted); margin-top: 0.15rem; }
.nav-pills {
  display: flex; flex-wrap: wrap; gap: 0.4rem;
  margin-top: 0.6rem;
}
.nav-pills a {
  display: inline-block;
  padding: 0.35rem 0.85rem;
  border-radius: 999px;
  border: 1px solid var(--line);
  background: var(--panel);
  color: var(--muted);
  text-decoration: none;
  font-size: 0.9rem;
  font-weight: 600;
}
.nav-pills a:hover, .nav-pills a.on {
  border-color: var(--accent);
  color: var(--accent);
  background: rgba(240,144,64,0.12);
}
.wrap { max-width: 920px; margin: 0 auto; padding: 1.5rem 1.25rem 4rem; }
.hero {
  padding: 2rem 0 1.5rem;
  border-bottom: 1px solid var(--line);
  margin-bottom: 2rem;
}
.hero .tag {
  display: inline-block;
  font-size: 0.75rem; font-weight: 700;
  text-transform: uppercase; letter-spacing: 0.1em;
  color: var(--accent); border: 1px solid var(--accent);
  padding: 0.2rem 0.6rem; border-radius: 999px;
  margin-bottom: 0.75rem;
}
.hero h2 { font-size: 2rem; color: var(--ink); line-height: 1.2; margin-bottom: 0.5rem; }
.hero p { color: var(--muted); font-size: 1.05rem; max-width: 40em; }
.concept-block {
  margin-bottom: 3rem;
  padding-bottom: 2.5rem;
  border-bottom: 1px solid var(--line);
}
.concept-block:last-child { border-bottom: none; }
.concept-num {
  font-size: 0.8rem; font-weight: 700;
  color: var(--accent); text-transform: uppercase;
  letter-spacing: 0.12em; margin-bottom: 0.35rem;
}
.concept-block h2 {
  font-size: 1.65rem; color: var(--accent2);
  margin-bottom: 0.35rem; line-height: 1.25;
}
.concept-tagline { font-size: 1.1rem; color: var(--muted); margin-bottom: 1.25rem; }
.card {
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  padding: 1.25rem 1.35rem;
  margin-bottom: 1rem;
}
.card h3 {
  font-size: 1rem; color: var(--accent);
  margin-bottom: 0.65rem; font-weight: 700;
  text-transform: uppercase; letter-spacing: 0.06em;
}
.card p, .card li { color: var(--muted); font-size: 1rem; line-height: 1.6; }
.card ul { margin: 0.5rem 0 0 1.25rem; }
.card li { margin: 0.35rem 0; }
.card li strong { color: var(--ink); }
.wf-screen {
  border: 2px solid var(--line);
  border-radius: var(--radius);
  overflow: hidden;
  background: #0e0805;
  margin: 1rem 0;
  font-size: 15px;
}
.wf-screen .wf-top {
  padding: 0.65rem 1rem;
  background: var(--panel2);
  border-bottom: 1px solid var(--line);
  color: var(--accent);
  font-weight: 700;
  font-size: 1rem;
}
.wf-screen .wf-body { display: flex; min-height: 140px; }
.wf-screen .wf-rail {
  width: 64px; padding: 0.5rem;
  background: var(--panel); border-right: 1px solid var(--line);
  display: flex; flex-direction: column; gap: 0.4rem; align-items: center;
}
.wf-screen .ico {
  width: 44px; height: 44px; border-radius: 8px;
  display: flex; align-items: center; justify-content: center;
  font-size: 1.2rem; background: var(--panel2);
  border: 1px solid var(--line);
}
.wf-screen .ico.on { border-color: var(--accent); background: rgba(240,144,64,0.15); }
.wf-screen .wf-main { flex: 1; padding: 0.75rem; }
.wf-screen .wf-tiles {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(90px, 1fr));
  gap: 0.5rem; margin-top: 0.5rem;
}
.wf-screen .wf-tile {
  padding: 0.65rem; text-align: center;
  border: 1px solid var(--line); border-radius: 8px;
  background: var(--panel2); color: var(--muted); font-size: 0.85rem;
}
.wf-screen .wf-tile strong { display: block; font-size: 1.1rem; color: var(--accent); }
.wf-screen .wf-bottom {
  display: flex; justify-content: center; gap: 0.5rem;
  padding: 0.5rem; background: var(--panel); border-top: 1px solid var(--line);
}
.wf-screen .wf-pill {
  padding: 0.3rem 0.75rem; border-radius: 12px;
  border: 1px solid var(--line); font-size: 0.85rem; color: var(--muted);
}
.wf-screen .wf-pill.on { border-color: var(--accent); color: var(--accent); }
.wf-screen .bubble {
  border-radius: 8px; padding: 0.55rem 0.75rem;
  margin-bottom: 0.45rem; font-size: 0.95rem; max-width: 90%;
}
.wf-screen .b-user { background: #2a1a10; color: #ffc070; margin-left: auto; }
.wf-screen .b-agent { background: #1a2818; color: var(--green); border: 1px solid #3a5a40; }
.wf-screen .b-thought { background: var(--panel2); color: var(--muted); font-size: 0.85rem; }
.wf-screen.wf-chat-only, .wf-screen .wf-chat-only { display: flex; flex-direction: column; }
.wf-screen .wf-tabs { display: flex; background: var(--panel); border-bottom: 1px solid var(--line); }
.wf-screen .wf-tab { flex: 1; text-align: center; padding: 0.5rem; font-size: 0.9rem; color: var(--muted); border-right: 1px solid var(--line); }
.wf-screen .wf-tab.on { color: var(--accent); border-bottom: 2px solid var(--accent); }
.wf-screen .wf-search { padding: 0.5rem 0.75rem; border: 1px dashed var(--line); border-radius: 8px; color: var(--muted); font-size: 0.9rem; margin-bottom: 0.5rem; }
.wf-screen .wf-scroll { padding: 0.75rem; display: flex; flex-direction: column; gap: 0.5rem; }
.wf-screen .wf-section { border: 1px solid var(--line); border-radius: 8px; padding: 0.65rem; background: var(--panel2); }
.wf-screen .wf-section h5 { color: var(--accent); font-size: 0.95rem; margin-bottom: 0.35rem; }
.wf-screen .chip { padding: 0.25rem 0.6rem; border-radius: 999px; border: 1px solid var(--line); font-size: 0.85rem; color: var(--muted); display: inline-block; margin: 0.15rem; }
.pros-cons { display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem; }
@media (max-width: 640px) { .pros-cons { grid-template-columns: 1fr; } }
.pros { border: 1px solid rgba(125,211,168,0.4); background: rgba(125,211,168,0.08); }
.cons { border: 1px solid rgba(224,128,112,0.4); background: rgba(224,128,112,0.08); }
.pros h4 { color: var(--green); }
.cons h4 { color: var(--red); }
.pros h4, .cons h4 { font-size: 0.85rem; margin-bottom: 0.4rem; text-transform: uppercase; }
table.matrix {
  width: 100%; border-collapse: collapse;
  font-size: 0.95rem; margin-top: 0.5rem;
}
table.matrix th, table.matrix td {
  border: 1px solid var(--line);
  padding: 0.55rem 0.65rem; text-align: left;
}
table.matrix th { background: var(--panel2); color: var(--accent); }
table.matrix td { color: var(--muted); }
.chips { display: flex; flex-wrap: wrap; gap: 0.35rem; margin: 0.5rem 0; }
.chip {
  padding: 0.25rem 0.65rem; border-radius: 999px;
  border: 1px solid var(--line); font-size: 0.85rem; color: var(--muted);
}
.chip.on { border-color: var(--accent); color: var(--accent); }
.synth-box {
  background: rgba(240,144,64,0.1);
  border: 1px solid var(--accent);
  border-radius: var(--radius);
  padding: 1.25rem;
  margin-top: 1rem;
}
.synth-box h3 { color: var(--accent2); margin-bottom: 0.5rem; }
footer {
  text-align: center; padding: 2rem;
  color: var(--muted); font-size: 0.9rem;
  border-top: 1px solid var(--line);
}
"""


def css_pdf_ergonomie_bundle() -> str:
    return "\n".join([
        css_base_pdf(),
        css_cover_pdf(),
        css_components_pdf(),
        css_wireframe_app(),
        css_audience_slides(),
        css_ergonomie_slides(),
        PRINT_RULES,
    ])


def css_pdf_unifiee_bundle() -> str:
    return "\n".join([
        css_base_pdf(),
        css_cover_pdf(),
        css_components_pdf(),
        css_wireframe_app(),
        css_audience_slides(),
        css_unifiee_slides(),
        PRINT_RULES,
    ])


def css_pdf_audience_bundle() -> str:
    return "\n".join([
        css_base_pdf(),
        css_cover_pdf(),
        css_components_pdf(),
        css_wireframe_app(),
        css_tuto_friendly(),
        css_audience_slides(),
        PRINT_RULES,
    ])


def css_pdf_bundle() -> str:
    return "\n".join([
        css_base_pdf(),
        css_cover_pdf(),
        css_components_pdf(),
        css_wireframe_app(),
        css_tuto_friendly(),
        PRINT_RULES,
    ])


def css_screen_gaia() -> str:
    """Styles écran pour index.html (navigateur)."""
    t = TOKENS
    return f"""
{FONT_IMPORT}
:root {{
  --bg: {t['bg_app']};
  --panel: {t['panel']};
  --panel2: {t['panel2']};
  --line: {t['line']};
  --accent: {t['accent']};
  --accent2: {t['accent_ink']};
  --ink: {t['ink_on_dark']};
  --muted: {t['muted_on_dark']};
  --green: #5fd38a;
  --red: #cf6b5a;
  --gold: #d4a853;
  --radius: {t['radius']};
  --radius-lg: {t['radius_lg']};
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
  font-family: {t['font']};
  background: var(--bg);
  color: var(--ink);
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
}}
header {{
  background: var(--panel);
  border-bottom: 1px solid var(--line);
  padding: 1.75rem 2rem 1.25rem;
  position: sticky; top: 0; z-index: 100;
}}
header h1 {{ font-size: 1.65rem; color: var(--accent); font-weight: 700; letter-spacing: -0.02em; }}
header p {{ color: var(--muted); margin-top: 0.35rem; font-size: 0.95rem; }}
.badge {{
  background: var(--panel2);
  border: 1px solid var(--line);
  border-radius: 999px;
  padding: 0.2rem 0.75rem;
  font-size: 0.72rem;
  color: var(--muted);
  font-weight: 500;
}}
.badge.accent {{ border-color: var(--accent); color: var(--accent); }}
nav {{
  background: var(--panel);
  border-bottom: 1px solid var(--line);
  padding: 0.5rem 1rem;
  display: flex; gap: 0.35rem; flex-wrap: wrap;
  position: sticky; top: 96px; z-index: 99;
}}
nav button {{
  background: transparent;
  border: 1px solid var(--line);
  color: var(--muted);
  padding: 0.35rem 0.7rem;
  border-radius: var(--radius);
  cursor: pointer;
  font-size: 0.78rem;
  font-family: inherit;
  transition: border-color 0.15s, color 0.15s;
}}
nav button:hover, nav button.active {{
  border-color: var(--accent);
  color: var(--accent);
  background: rgba(94, 234, 212, 0.06);
}}
main {{ max-width: 1080px; margin: 0 auto; padding: 2rem 1.5rem 4rem; }}
h2 {{
  font-size: 1.35rem;
  color: var(--accent);
  font-weight: 700;
  letter-spacing: -0.02em;
  margin-bottom: 0.85rem;
  padding-bottom: 0.45rem;
  border-bottom: 1px solid var(--line);
}}
h3 {{ font-size: 1.05rem; color: var(--ink); margin: 1.25rem 0 0.45rem; font-weight: 600; }}
p, li {{ color: var(--muted); }}
.hero-img {{
  width: 100%;
  border-radius: var(--radius-lg);
  border: 1px solid var(--line);
  margin: 1rem 0;
}}
.card-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 1rem; margin: 1rem 0; }}
.card {{
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
  padding: 1.1rem;
}}
.card h4 {{ color: var(--accent); margin-bottom: 0.4rem; font-size: 0.95rem; }}
.mermaid {{ background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius-lg); padding: 1rem; margin: 1rem 0; }}
footer {{ text-align: center; padding: 2rem; color: var(--muted); font-size: 0.8rem; border-top: 1px solid var(--line); margin-top: 2rem; }}
"""
