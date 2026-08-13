#!/usr/bin/env python3
"""Génère présentations Famille & Entreprise (HTML → PDF)."""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from apps.registry import EXPERT_NAV_GROUPS, get_app  # noqa: E402
from audience_content import META, MODULE_ORDER, MODULES  # noqa: E402
from core.companion_vibes import list_vibes, market_comparison_rows  # noqa: E402
from presentation_theme import css_pdf_audience_bundle  # noqa: E402

PRES = ROOT / "docs" / "presentation"
TUTORIALS = PRES / "modules_tutorials.json"
TRUST = PRES / "trust_by_module.json"
IMG = "../tuto/screenshots"


def _esc(s: str) -> str:
    return html.escape(s, quote=True)


def _group_for(app_id: str) -> str:
    for title, ids in EXPERT_NAV_GROUPS:
        if app_id in ids:
            return title
    return "🧊 Accueil"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _demo_steps(meta: dict, app_id: str, n: int = 3) -> list[str]:
    steps = meta.get(app_id, {}).get("steps") or []
    out: list[str] = []
    for s in steps[:n]:
        s = s.strip()
        if s.startswith("Lance") or s.startswith("Ouvre"):
            continue  # skip generic first steps for slides
        out.append(s)
    if len(out) < 2:
        out = [s.strip() for s in steps[:n]]
    return out[:n] or ["Ouvrir le module dans la sidebar expert.", "Suivre les boutons du panneau."]


def _nl_phrase(meta: dict, app_id: str) -> str:
    nl = meta.get(app_id, {}).get("nl") or []
    if nl:
        p = nl[0]
        return p if p.startswith("«") else f"« {p} »"
    return ""


def _module_slide(app_id: str, audience: str, meta: dict, trust: dict) -> str:
    app = get_app(app_id)
    if not app:
        return ""
    custom = MODULES.get(app_id, {}).get(audience, {})
    m = meta.get(app_id, {})
    t = trust.get(app_id, {})
    group = _group_for(app_id)
    headline = custom.get("headline") or m.get("purpose") or app.description
    possibilities = custom.get("possibilities") or []
    limits = custom.get("limits") or []
    if not limits and m.get("trust"):
        limits.append(m["trust"])
    if t.get("summary") and t["summary"] not in limits:
        limits.append(t["summary"])
    demo = _demo_steps(meta, app_id)
    phrase = _nl_phrase(meta, app_id)

    poss_html = "".join(f"<li>{_esc(p)}</li>" for p in possibilities[:4])
    lim_html = "".join(f"<li>{_esc(l)}</li>" for l in limits[:4])
    demo_html = "".join(f"<li>{_esc(d)}</li>" for d in demo)
    phrase_html = f'<div class="slide-phrase">💬 {phrase}</div>' if phrase else ""

    return f"""
<div class="page slide slide-module">
  <div class="slide-eyebrow">Module · {_esc(group)}</div>
  <span class="slide-tag">{_esc(app_id)}</span>
  <h2><span class="mod-icon">{app.icon}</span> {_esc(app.title)}</h2>
  <p class="mod-headline">{_esc(headline)}</p>
  <div class="slide-grid-3">
    <div class="slide-box demo">
      <h4>🎬 Démonstration</h4>
      <ol>{demo_html}</ol>
    </div>
    <div class="slide-box can">
      <h4>✅ Possibilités réelles</h4>
      <ul>{poss_html}</ul>
    </div>
    <div class="slide-box limit">
      <h4>⚠ Limites réelles</h4>
      <ul>{lim_html}</ul>
    </div>
  </div>
  {phrase_html}
</div>"""


def _cover(audience: str, m: dict) -> str:
    return f"""
<div class="page slide-cover {audience}">
  <span class="aud-badge">{_esc(m['tag'])}</span>
  <h1>{m['cover_title']}</h1>
  <p class="cover-sub">{_esc(m['cover_sub'])}</p>
  <div class="stat-band">
    <div class="stat-box"><strong>21</strong><span>Modules</span></div>
    <div class="stat-box"><strong>2</strong><span>Modes</span></div>
    <div class="stat-box"><strong>5</strong><span>Groupes</span></div>
    <div class="stat-box"><strong>0</strong><span>Trust défaut</span></div>
  </div>
  <span class="cover-pill">{_esc(m['pill'])}</span>
  <div class="cover-foot">
    <span>Gaia-Opal v1.2 · Août 2026</span>
    <span>21 fiches modules incluses</span>
  </div>
</div>"""


def _general_slide(audience: str, m: dict) -> str:
    cards = "".join(
        f'<div class="point-card"><div class="pc-icon">{ic}</div>'
        f"<strong>{_esc(t)}</strong><span>{_esc(d)}</span></div>"
        for ic, t, d in m["general_points"]
    )
    return f"""
<div class="page slide">
  <div class="slide-eyebrow">Présentation générale</div>
  <h2>{_esc(m['general_title'])}</h2>
  <p class="slide-lead">{_esc(m['general_lead'])}</p>
  <div class="grid-4">{cards}</div>
</div>"""


def _audience_slide(m: dict) -> str:
    items = "".join(f"<li>{_esc(i)}</li>" for i in m["audience_items"])
    return f"""
<div class="page slide">
  <div class="slide-eyebrow">Public cible</div>
  <h2>{_esc(m['audience_title'])}</h2>
  <ul class="bullet-list">{items}</ul>
</div>"""


def _modes_slide(audience: str, m: dict) -> str:
    img = f"{IMG}/01-fenetre-mode-simple.png"
    img_expert = f"{IMG}/04-fenetre-mode-expert.png"
    return f"""
<div class="page slide">
  <div class="slide-eyebrow">Deux modes de fonctionnement</div>
  <h2>Mode simple &amp; Mode expert</h2>
  <p class="slide-lead">{_esc(m['modes_tip'])}</p>
  <div class="split split-wide">
    <div class="shot-frame">
      <img src="{img}" alt="Mode simple"/>
      <div class="shot-caption">Mode simple — chat + média (défaut)</div>
    </div>
    <div class="shot-frame">
      <img src="{img_expert}" alt="Mode expert"/>
      <div class="shot-caption">Mode expert — 5 groupes · 20 modules</div>
    </div>
  </div>
  <div class="mode-compare">
    <div class="mode-box simple">
      <h3>🧊 Mode simple</h3>
      <ul>
        <li>Chat Ga-ia type assistant personnel</li>
        <li>Caméra, micro, autopilot intégrés</li>
        <li>Aucun code · suggestions cliquables</li>
        <li>Idéal : usage quotidien</li>
      </ul>
    </div>
    <div class="mode-box expert">
      <h3>⚙ Mode expert</h3>
      <ul>
        <li>Sidebar 5 domaines thématiques</li>
        <li>Contrôle fin de chaque outil</li>
        <li>Colonne statut système</li>
        <li>Retour « Interface simple » en 1 clic</li>
      </ul>
    </div>
  </div>
</div>"""


def _journey_slide(m: dict) -> str:
    steps = "".join(
        f'<div class="step"><div class="num">{ic}</div><p><strong>{_esc(t)}</strong><br>{_esc(d)}</p></div>'
        for ic, t, d in m["journey_steps"]
    )
    return f"""
<div class="page slide">
  <div class="slide-eyebrow">Scénario d'usage</div>
  <h2>{_esc(m['journey_title'])}</h2>
  <div class="flow">{steps}</div>
</div>"""


def _trust_slide(m: dict) -> str:
    items = "".join(f'<div class="trust-item">{_esc(p)}</div>' for p in m["trust_points"])
    return f"""
<div class="page slide">
  <div class="slide-eyebrow">Sécurité</div>
  <h2>{_esc(m['trust_title'])}</h2>
  <div class="trust-list">{items}</div>
</div>"""


def _companion_slide() -> str:
    rows = market_comparison_rows()
    table_rows = "".join(
        f"<tr><td>{_esc(r[0])}</td><td style='color:var(--muted);font-size:0.68rem'>"
        f"{_esc(r[1])}</td><td style='color:var(--accent);font-size:0.68rem'>{_esc(r[2])}</td></tr>"
        for r in rows
    )
    vibes = "".join(
        f'<span class="pill">{v.emoji} {v.label}</span>' for v in list_vibes() if v.id != "discover"
    )
    return f"""
<div class="page slide">
  <div class="slide-eyebrow">Compagnon vivant</div>
  <h2>Usages populaires → Gaia en local</h2>
  <p class="slide-lead">Les assistants IA du marché inspirent nos <strong>ambiances</strong> dans le chat — tout s'exécute sur votre PC, sans abonnement cloud.</p>
  <div class="hero-pills" style="margin-bottom:0.65rem">{vibes}</div>
  <table style="font-size:0.7rem">
    <tr><th>Usage</th><th>Inspiration marché</th><th>Gaia-Opal</th></tr>
    {table_rows}
  </table>
  <div class="tip">Mode simple : barre d'ambiances sous l'en-tête · suggestions adaptées · docs/COMPAGNON-VIVANT.md</div>
</div>"""


def _map_slide(audience: str) -> str:
    chips: list[str] = []
    for title, ids in EXPERT_NAV_GROUPS:
        icons = "".join((get_app(i).icon if get_app(i) else "?") for i in ids[:4])
        chips.append(
            f'<div class="map-chip"><strong>{title.split(" ", 1)[0]}</strong>'
            f'{_esc(title.split(" ", 1)[-1] if " " in title else title)}<br>'
            f'<span style="font-size:0.9rem">{icons}</span></div>'
        )
    label = "maison" if audience == "family" else "entreprise"
    return f"""
<div class="page slide">
  <div class="slide-eyebrow">Vue d'ensemble</div>
  <h2>21 modules — 5 groupes</h2>
  <p class="slide-lead">Chaque module dispose d'une fiche dédiée dans ce guide {_esc(label)} avec démo, possibilités et limites réelles.</p>
  <div class="map-compact">{''.join(chips)}</div>
  <div class="tip">Les fiches suivantes détaillent chaque outil dans l'ordre {_esc('familial' if audience == 'family' else 'métier')}.</div>
</div>"""


def _closing_slide(m: dict) -> str:
    return f"""
<div class="page slide">
  <div class="slide-eyebrow">Conclusion</div>
  <h2>{_esc(m['closing_title'])}</h2>
  <p class="slide-lead">{_esc(m['closing_text'])}</p>
  <div class="launcher-grid">
    <div class="launcher"><strong>Mode simple</strong><br><code>Lancer-GaiaOpal-Mode-Simple.bat</code></div>
    <div class="launcher"><strong>Mode expert</strong><br><code>Lancer-GaiaOpal-Mode-Expert.bat</code></div>
    <div class="launcher"><strong>Avec Ollama</strong><br><code>Lancer-GaiaOpal-Avec-Ollama.bat</code></div>
    <div class="launcher"><strong>Tutoriel PDF</strong><br><code>Gaia-Opal-Tuto-Modes.pdf</code></div>
  </div>
  <div class="slide-end">
    <strong>Ga-ia est prête — explorez module par module 🧊</strong>
    <span>github.com/Eliian3009/Gaia-Supervisor</span>
  </div>
</div>"""


def build_html(audience: str) -> str:
    if audience not in META:
        raise ValueError(f"audience inconnue: {audience}")
    m = META[audience]
    meta = {x["id"]: x for x in _load_json(TUTORIALS).get("modules", [])}
    trust = _load_json(TRUST)

    parts = [
        _cover(audience, m),
        _general_slide(audience, m),
        _audience_slide(m),
        _modes_slide(audience, m),
        _journey_slide(m),
    ]
    if audience == "enterprise":
        parts.append(_trust_slide(m))
    parts.append(_companion_slide())
    parts.append(_map_slide(audience))
    for app_id in MODULE_ORDER[audience]:
        slide = _module_slide(app_id, audience, meta, trust)
        if slide:
            parts.append(slide)
    parts.append(_closing_slide(m))

    css = css_pdf_audience_bundle()
    title = "Famille" if audience == "family" else "Entreprise"
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8"/>
  <title>Gaia-Opal — Présentation {title}</title>
  <style>{css}</style>
</head>
<body>
{''.join(parts)}
</body>
</html>"""


def main() -> int:
    jobs = [
        ("family", PRES / "presentation-famille.html"),
        ("enterprise", PRES / "presentation-entreprise.html"),
    ]
    for audience, out in jobs:
        html_doc = build_html(audience)
        out.write_text(html_doc, encoding="utf-8")
        pages = html_doc.count('class="page')
        print(f"OK: {out.name} ({len(html_doc)} bytes, ~{pages} pages)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
