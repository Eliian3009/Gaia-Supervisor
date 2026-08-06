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
@media print {
  body { background: #fff; }
  .page { box-shadow: none !important; margin: 0; max-width: none; }
  * { -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }
}
@page { size: A4; margin: 0; }
"""


def css_root_pdf() -> str:
    t = TOKENS
    return f"""
:root {{
  --bg: {t['paper_bg']};
  --paper: {t['paper']};
  --panel: #f8fafb;
  --line: {t['line_light']};
  --ink: {t['ink']};
  --muted: {t['muted']};
  --accent: {t['accent_ink']};
  --accent-dark: {t['accent_dark']};
  --accent-soft: #ccfbf1;
  --success-bg: {t['success_bg']};
  --success-border: {t['success_border']};
  --success-ink: {t['success_ink']};
  --warn-bg: {t['warn_bg']};
  --warn-border: {t['warn_border']};
  --warn-ink: {t['warn_ink']};
  --radius: {t['radius']};
  --radius-lg: {t['radius_lg']};
  --shadow: 0 2px 12px rgba(15, 23, 42, 0.06);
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
  background: var(--bg);
  color: var(--ink);
  font-size: 10pt;
  line-height: 1.5;
  -webkit-font-smoothing: antialiased;
}}
.page {{
  background: var(--paper);
  max-width: 210mm;
  margin: 0 auto 1rem;
  page-break-after: always;
  overflow: hidden;
  box-shadow: var(--shadow);
}}
.page-body {{ padding: 16mm 18mm; min-height: 277mm; }}
h2 {{
  color: var(--accent-dark);
  font-size: 1.25rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  margin-bottom: 0.4rem;
  padding-bottom: 0.35rem;
  border-bottom: 2px solid var(--accent-soft);
}}
.lead {{ color: var(--muted); margin-bottom: 0.85rem; line-height: 1.55; max-width: 42em; }}
table {{ width: 100%; border-collapse: collapse; font-size: 0.82rem; margin: 0.5rem 0; }}
th, td {{ border: 1px solid var(--line); padding: 0.4rem 0.5rem; text-align: left; vertical-align: top; }}
th {{ background: var(--panel); color: var(--accent-dark); font-weight: 600; }}
"""


def css_cover_pdf() -> str:
    t = TOKENS
    return f"""
.page-cover {{
  min-height: 277mm;
  background: {t['accent_dark']};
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
  background: var(--panel);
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
  background: var(--paper);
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
  background: var(--paper);
}
.step .num {
  width: 28px; height: 28px;
  background: var(--accent);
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
.bl-user { background: #eff6ff; color: #1e40af; }
.bl-thought { background: #f8fafc; color: #475569; }
.bl-agent { background: var(--success-bg); color: var(--success-ink); }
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
/* ── Tutoriel friendly ── */
.page-tuto {{ padding: 14mm 16mm; min-height: 277mm; display: flex; flex-direction: column; }}
.page-tuto h2 {{ margin-bottom: 0.25rem; }}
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
  background: var(--paper);
}}
.journey-item .ji-num {{
  width: 26px; height: 26px;
  background: var(--accent);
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
  background: var(--paper);
}}
.step-card .sc-num {{
  flex-shrink: 0;
  width: 24px; height: 24px;
  background: var(--accent-soft);
  color: var(--accent-dark);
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
  background: var(--paper);
  border: 1px solid var(--line);
  border-left: 3px solid var(--accent);
  font-size: 0.78rem;
  color: var(--ink);
  line-height: 1.35;
}}
.chip-f em {{ color: var(--accent-dark); font-style: normal; font-weight: 600; }}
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
.mode-box.expert {{ background: var(--panel); }}
.mode-box.expert h3 {{ color: var(--accent-dark); font-size: 0.85rem; margin-bottom: 0.35rem; }}
.mode-box.expert li {{ color: var(--muted); font-size: 0.75rem; margin: 0.2rem 0 0.2rem 1rem; }}
.help-grid {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.45rem;
}}
.help-item {{
  padding: 0.5rem 0.6rem;
  border-radius: var(--radius);
  border: 1px solid var(--line);
  background: var(--paper);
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
  background: var(--accent-soft);
  font-size: 0.62rem;
  color: var(--accent-dark);
  font-weight: 600;
  line-height: 1.3;
}}
.page-end {{
  margin-top: auto;
  text-align: center;
  padding: 1rem;
  border-top: 1px solid var(--line);
}}
.page-end strong {{ display: block; font-size: 0.95rem; color: var(--accent-dark); margin-bottom: 0.25rem; }}
.page-end span {{ font-size: 0.75rem; color: var(--muted); }}
"""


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
