#!/usr/bin/env python3
"""Génère la présentation ergonomie — comparaison des 24 modules (HTML → PDF)."""
from __future__ import annotations

import html
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from apps.registry import get_app  # noqa: E402
from core.module_ergonomics import (  # noqa: E402
    compare_by_tier,
    comparison_matrix,
    list_ergonomics,
    nav_groups_simple,
    tier_info,
)
from presentation_theme import css_pdf_ergonomie_bundle  # noqa: E402

PRES = ROOT / "docs" / "presentation"
OUT_HTML = PRES / "presentation-ergonomie.html"


def _esc(s: str) -> str:
    return html.escape(s, quote=True)


def _resolve_screen(rel: str) -> str:
    if not rel:
        return ""
    if rel.startswith("../validation/"):
        path = ROOT / "docs" / rel.removeprefix("../")
    elif rel.startswith("screenshots/"):
        path = ROOT / "docs" / "tuto" / rel
    else:
        path = PRES / rel
    if path.is_file():
        try:
            return path.relative_to(PRES).as_posix()
        except ValueError:
            return Path(os.path.relpath(path, PRES)).as_posix()
    fallback = ROOT / "docs" / "validation" / "screenshots" / Path(rel).name
    if fallback.is_file():
        try:
            return fallback.relative_to(PRES).as_posix()
        except ValueError:
            return Path(os.path.relpath(fallback, PRES)).as_posix()
    return ""


def _complexity_dots(n: int) -> str:
    n = max(1, min(5, n))
    cls = f"cpx-{n}"
    filled = "●" * n
    empty = "○" * (5 - n)
    return f'<span class="{cls}">{filled}{empty}</span>'


def _cover() -> str:
    return """
<div class="page slide-cover ergo-cover">
  <span class="tag">Guide ergonomie · v1.2</span>
  <h1>24 modules — usage simple &amp; expert</h1>
  <p class="sub">Comparaison visuelle · 7 agents · chat plein écran · captures réelles</p>
  <div class="stat-band">
    <div class="stat-box"><strong>24</strong><span>Modules</span></div>
    <div class="stat-box"><strong>7</strong><span>Agents</span></div>
    <div class="stat-box"><strong>5</strong><span>Groupes rapides</span></div>
    <div class="stat-box"><strong>GAIA_SIMPLE_UI</strong><span>Vue simplifiée</span></div>
  </div>
  <span class="cover-pill">Famille · télétravail · sans jargon technique</span>
</div>"""


def _intro() -> str:
  principles = [
      ("💬 Chat d'abord", "Le mode simple route vers les bons outils — 7 agents, pas besoin d'ouvrir 24 apps."),
      ("🟢 Actions primaires", "Gros boutons visibles · options avancées masquées derrière « ＋ Options »."),
      ("🔒 Trust=0", "Mail, réseau, deploy — confirmation humaine avant toute action réseau."),
  ]
  pills = "".join(
      f'<div class="ergo-principle"><strong>{_esc(t)}</strong>{_esc(d)}</div>'
      for t, d in principles
  )
  quick = "".join(
      f'<span class="quick-pill">{_esc(emoji)} {_esc(short)}</span>'
      for emoji, short, _ in nav_groups_simple()
  )
  shot = _resolve_screen("screenshots/01-fenetre-mode-simple.png")
  img = f'<img class="hero-img" src="{_esc(shot)}" alt="Mode simple"/>' if shot else ""
  return f"""
<div class="page slide slide-ergo">
  <div class="slide-eyebrow">Principes</div>
  <h2>Ergonomie Gaia-Opal</h2>
  <p class="slide-lead">Chaque module a été <strong>comparé et simplifié</strong> pour un usage familial : résultat en français, JSON repliable, interface minimaliste chat plein écran.</p>
  <div class="ergo-intro-grid">{pills}</div>
  {img}
  <div class="quick-bar-demo">
    <strong>Mode simple — 7 agents spécialisés</strong>
    <div class="quick-pills">{quick}</div>
    <div style="margin-top:0.35rem;font-size:0.62rem">Combo agent · tiroirs 🧠 savoir et 📷 média · bascule Expert pour les 24 modules.</div>
  </div>
</div>"""


def _matrix_slide() -> str:
    rows_html = []
    for row in comparison_matrix():
        rows_html.append(
            f"<tr>"
            f"<td><strong>{_esc(row['icon'])} {_esc(row['title'])}</strong><br>"
            f"<code style='font-size:0.55rem'>{_esc(row['id'])}</code></td>"
            f"<td><span class='tier-badge'>{_esc(row['tier'])}</span></td>"
            f"<td>{_complexity_dots(row['complexity'])}</td>"
            f"<td style='text-align:center'>{_esc(row['chat'])}</td>"
            f"<td style='text-align:center'>{row['clicks']}</td>"
            f"<td>{_esc(row['actions'])}</td>"
            f"</tr>"
        )
    return f"""
<div class="page slide slide-ergo">
  <div class="slide-eyebrow">Comparaison</div>
  <h2>Matrice des 24 modules</h2>
  <p class="slide-lead">Tier · complexité (1=facile → 5=expert) · priorité chat · clics typiques · actions simplifiées.</p>
  <div class="matrix-wrap">
    <table>
      <tr>
        <th>Module</th><th>Tier</th><th>Cplx</th><th>Chat</th><th>Clics</th><th>Actions simples</th>
      </tr>
      {''.join(rows_html)}
    </table>
  </div>
  <div class="tip">Variable <code>GAIA_SIMPLE_UI=1</code> (défaut) — mettre <code>0</code> pour la vue expert complète dans chaque panneau.</div>
</div>"""


def _module_card(mod) -> str:
    app = get_app(mod.app_id)
    title = app.title if app else mod.app_id
    icon = app.icon if app else "□"
    shot = _resolve_screen(mod.screen)
    img = (
        f'<img class="ergo-shot" src="{_esc(shot)}" alt="{_esc(title)}"/>'
        if shot
        else '<div class="ergo-shot"></div>'
    )
    actions = "".join(f'<span class="ergo-btn">{_esc(a.label)}</span>' for a in mod.primary_actions[:4])
    hints = " · ".join(f"« {a.hint} »" for a in mod.primary_actions[:2])
    adv = ""
    if mod.advanced_hidden:
        adv = f"<div class='ergo-chat'>Masqué : {_esc(', '.join(mod.advanced_hidden[:3]))}</div>"
    return f"""
<div class="ergo-card">
  {img}
  <div class="ergo-card-head">
    <h3>{icon} {_esc(title)}</h3>
    <div class="meta">{_esc(mod.tier_label)} · {_complexity_dots(mod.complexity)} · {mod.clicks_typical} clic(s)</div>
  </div>
  <div class="ergo-card-body">
    <p>{_esc(mod.simple_summary)}</p>
    <div class="ergo-actions">{actions}</div>
    <div class="ergo-chat">{_esc(hints)}</div>
    {adv}
  </div>
</div>"""


def _tier_slides() -> list[str]:
    slides: list[str] = []
    by_tier = compare_by_tier()
    order = ["quotidien", "creer", "communication", "maison", "avance", "technique"]
    for tier in order:
        mods = by_tier.get(tier, [])
        if not mods:
            continue
        label, hint = tier_info(tier)
        chunks = [mods[i : i + 2] for i in range(0, len(mods), 2)]
        for idx, pair in enumerate(chunks):
            cards = "".join(_module_card(m) for m in pair)
            subtitle = hint if idx == 0 else ""
            head = (
                f'<div class="ergo-tier-head"><strong>{_esc(label)}</strong> — {_esc(subtitle)}</div>'
                if subtitle
                else f'<div class="ergo-tier-head"><strong>{_esc(label)}</strong> (suite)</div>'
            )
            slides.append(f"""
<div class="page slide slide-ergo">
  <div class="slide-eyebrow">Fiches modules</div>
  {head}
  <div class="ergo-duo">{cards}</div>
</div>""")
    return slides


def _closing() -> str:
    return """
<div class="page slide">
  <div class="slide-eyebrow">Conclusion</div>
  <h2>Prêt pour un usage quotidien</h2>
  <p class="slide-lead">Mode simple pour parler · mode expert pour affiner · chaque module garde ses options avancées sans encombrer l'écran.</p>
  <div class="launcher-grid">
    <div class="launcher"><strong>Mode simple</strong><br><code>Lancer-GaiaOpal-Mode-Simple.bat</code></div>
    <div class="launcher"><strong>Captures modules</strong><br><code>scripts\\Capture-All-Modules.bat</code></div>
    <div class="launcher"><strong>Tutoriel PDF</strong><br><code>Gaia-Opal-Tuto-Fonctionnement.pdf</code></div>
    <div class="launcher"><strong>Ce guide</strong><br><code>Gaia-Opal-Presentation-Ergonomie.pdf</code></div>
  </div>
  <div class="slide-end">
    <strong>Ga-ia — compagnon local, ergonomique 🧊</strong>
    <span>github.com/Eliian3009/Gaia-Supervisor</span>
  </div>
</div>"""


def build_html() -> str:
    parts = [_cover(), _intro(), _matrix_slide(), *_tier_slides(), _closing()]
    css = css_pdf_ergonomie_bundle()
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8"/>
  <title>Gaia-Opal — Ergonomie des 24 modules</title>
  <style>{css}</style>
</head>
<body>
{''.join(parts)}
</body>
</html>"""


def main() -> int:
    assert len(list_ergonomics()) == 24, "24 modules attendus"
    doc = build_html()
    OUT_HTML.write_text(doc, encoding="utf-8")
    pages = doc.count('class="page')
    print(f"OK: {OUT_HTML.name} ({len(doc)} bytes, ~{pages} pages)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
