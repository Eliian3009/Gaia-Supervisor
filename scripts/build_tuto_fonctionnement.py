#!/usr/bin/env python3
"""Génère tutoriel fonctionnement — Markdown + HTML (+ PDF via export)."""
from __future__ import annotations

import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from presentation_theme import css_pdf_bundle  # noqa: E402
from tuto_fonctionnement_content import AMBIANCES, build_modules  # noqa: E402

OUT_MD = ROOT / "docs" / "tuto" / "TUTO-FONCTIONNEMENT.md"
OUT_HTML = ROOT / "docs" / "tuto" / "tuto-fonctionnement.html"


def _esc(s: str) -> str:
    return html.escape(s, quote=True)


def build_markdown() -> str:
    lines = [
        "# Tutoriel de fonctionnement — Gaia-Opal v1.2",
        "",
        "*Guide illustré · mode simple · mode expert · 21 modules · compagnon vivant*",
        "",
        "> **Pour qui ?** Famille, télétravail, curieux — sans connaître le code.",
        "",
        "---",
        "",
        "## Sommaire",
        "",
        "1. [Démarrage rapide](#1-démarrage-rapide)",
        "2. [Mode simple — le chat](#2-mode-simple--le-chat)",
        "3. [Ambiances compagnon vivant](#3-ambiances-compagnon-vivant)",
        "4. [Caméra et micro](#4-caméra-et-micro)",
        "5. [Mode expert — 5 groupes](#5-mode-expert--5-groupes)",
        "6. [Les 21 modules en détail](#6-les-21-modules-en-détail)",
        "7. [Trust et sécurité](#7-trust-et-sécurité)",
        "8. [Commandes utiles](#8-commandes-utiles)",
        "",
        "---",
        "",
        "## 1. Démarrage rapide",
        "",
        "| Élément | Détail |",
        "|---------|--------|",
        "| **Lancement** | `Lancer-GaiaOpal-Mode-Simple.bat` |",
        "| **Système** | Windows 10/11 · Python 3.11 + PyQt6 |",
        "| **Hors ligne** | Agenda, fichiers, 3D, voix — sans Internet |",
        "| **Ollama** | Optionnel — améliore le chat (`Lancer-GaiaOpal-Avec-Ollama.bat`) |",
        "",
        "**Résultat attendu :** fenêtre sombre Gaia Crystal, chat à gauche, média à droite.",
        "",
        "![Mode simple — fenêtre principale](screenshots/01-fenetre-mode-simple.png)",
        "",
        "---",
        "",
        "## 2. Mode simple — le chat",
        "",
        "Ga-ia est votre assistant dans **une seule fenêtre** — pas besoin de choisir parmi 21 apps.",
        "",
        "### Anatomie de l'écran",
        "",
        "| Zone | Rôle |",
        "|------|------|",
        "| **En-tête** | Ga-ia · Mode autonome · Mode expert |",
        "| **Ambiances** | Barre scrollable — change les suggestions |",
        "| **Chat** | Bulles Vous / Réflexion / Ga-ia |",
        "| **Suggestions** | 4 boutons cliquables sous le chat |",
        "| **Média** | Caméra + micro à droite |",
        "",
        "![Conversation exemple](screenshots/02-mode-simple-conversation.png)",
        "",
        "### Les bulles",
        "",
        "| Bulle | Couleur | Signification |",
        "|-------|---------|---------------|",
        "| **Vous** | Bleue | Votre message |",
        "| **Réflexion** | Grise | Ce que Ga-ia comprend |",
        "| **Ga-ia** | Verte | Réponse finale |",
        "| **Action** | Orange | Confirmation (caméra, ambiance…) |",
        "",
        "### Exemple pas à pas",
        "",
        "1. Cliquez **« Que peux-tu faire pour moi ? »**",
        "2. Lisez la réponse en français simple",
        "3. Essayez **« Crée une image d'un coucher de soleil »**",
        "4. La génération se lance (GPU recommandé)",
        "",
        "---",
        "",
        "## 3. Ambiances compagnon vivant",
        "",
        "Sous l'en-tête, une rangée d'**ambiances** adapte les suggestions au style d'usage souhaité.",
        "",
        "![Ambiance Voix & images](../validation/screenshots/cube-voice-image.png)",
        "",
        "| Ambiance | Usage | Modules |",
        "|----------|-------|---------|",
    ]
    for label, tag, mods in AMBIANCES:
        lines.append(f"| {label} | {tag} | {mods} |")
    lines.extend([
        "",
        "**Comment :** cliquez une ambiance → les 4 suggestions changent → essayez-en une.",
        "",
        "Voir aussi : `docs/COMPAGNON-VIVANT.md`",
        "",
        "---",
        "",
        "## 4. Caméra et micro",
        "",
        "Panneau **📷 Caméra & 🎤 Micro** à droite du chat :",
        "",
        "1. Choisissez la caméra dans la liste",
        "2. **Activer la caméra** → aperçu live",
        "3. **Activer le micro** → barres de niveau",
        "4. **Masquer** pour agrandir le chat",
        "",
        "Par le chat : *« Montre ma caméra »* · *« Active le micro »*",
        "",
        "![Mode simple avec média](screenshots/01-fenetre-mode-simple.png)",
        "",
        "---",
        "",
        "## 5. Mode expert — 5 groupes",
        "",
        "Cliquez **⚙ Mode expert** — la sidebar gauche et la colonne d'état réapparaissent.",
        "",
        "![Mode expert](../validation/screenshots/00-expert-chat.png)",
        "",
        "| Groupe | Modules |",
        "|--------|---------|",
        "| 💬 Parler & Créer | Chat, Rêves, 3D, Voix |",
        "| 📅 Quotidien | Agenda, Courriel, Fichiers, Réseau |",
        "| 🏠 Environnement | Maison, Sense, World, Vision |",
        "| 🚀 Agent & Ops | Autopilot, Skills, Fleet, Deploy |",
        "| 🔧 Technique | Terminal, Code Graph, Santé, GitHub |",
        "",
        "![Sidebar 5 groupes](screenshots/04-fenetre-mode-expert.png)",
        "",
        "Retour mode simple : bouton **Interface simple** en haut.",
        "",
        "---",
        "",
        "## 6. Les 21 modules en détail",
        "",
    ])
    for m in build_modules():
        lines.append(f"### {m.icon} {m.title} (`{m.app_id}`)")
        lines.append("")
        lines.append(f"**Groupe :** {m.group}")
        lines.append("")
        lines.append(m.summary)
        lines.append("")
        lines.append(f"![{m.title}]({m.screen})")
        lines.append("")
        if m.steps:
            lines.append("**Étapes :**")
            for i, step in enumerate(m.steps, 1):
                lines.append(f"{i}. {step}")
            lines.append("")
        if m.phrases:
            lines.append("**Phrases à essayer :**")
            for p in m.phrases:
                lines.append(f"- *« {p} »*")
            lines.append("")
        if m.limits:
            lines.append("**Limites réelles (v1.2) :**")
            for lim in m.limits:
                lines.append(f"- ⚠ {lim}")
            lines.append("")
        lines.append("---")
        lines.append("")
    lines.extend([
        "## 7. Trust et sécurité",
        "",
        "| Niveau | Comportement |",
        "|--------|--------------|",
        "| **Trust=0** (défaut) | Mail, Wi-Fi, deploy bloqués depuis le chat |",
        "| **Confirmation** | Dialogue + jeton pour actions sensibles |",
        "| **Autopilot ON** | Trust=1 — certaines actions sans re-clic |",
        "| **Kill-switch** | Arrêt d'urgence Autopilot |",
        "",
        "![Mode autonome](screenshots/03-mode-simple-autopilot.png)",
        "",
        "---",
        "",
        "## 8. Commandes utiles",
        "",
        "```bat",
        "Lancer-GaiaOpal-Mode-Simple.bat    REM usage quotidien",
        "Lancer-GaiaOpal-Mode-Expert.bat    REM 21 modules",
        "Lancer-GaiaOpal-Avec-Ollama.bat    REM chat amélioré",
        "scripts\\Capture-All-Modules.bat     REM régénérer les screens",
        "Lancer-Phase-Correction.bat        REM validation complète",
        "```",
        "",
        "**PDF associés :**",
        "- `docs/presentation/exports/Gaia-Opal-Tuto-Modes.pdf`",
        "- `docs/presentation/exports/Gaia-Opal-Presentation-Famille.pdf`",
        "",
        "*Gaia-Opal v1.2 · Trust=0 · Offline-first · Août 2026*",
    ])
    return "\n".join(lines)


def build_html_doc() -> str:
    modules = build_modules()
    mod_sections: list[str] = []
    for m in modules:
        steps = "".join(f"<li>{_esc(s)}</li>" for s in m.steps)
        phrases = "".join(f'<li class="phrase">« {_esc(p)} »</li>' for p in m.phrases)
        limits = "".join(f"<li>{_esc(l)}</li>" for l in m.limits)
        mod_sections.append(f"""
<section class="module" id="mod-{_esc(m.app_id)}">
  <div class="mod-head">
    <span class="mod-icon">{m.icon}</span>
    <div>
      <h3>{_esc(m.title)}</h3>
      <span class="mod-group">{_esc(m.group)} · <code>{_esc(m.app_id)}</code></span>
    </div>
  </div>
  <p class="mod-summary">{_esc(m.summary)}</p>
  <figure class="shot">
    <img src="{_esc(m.screen)}" alt="{_esc(m.title)}"/>
    <figcaption>Capture — module {_esc(m.title)}</figcaption>
  </figure>
  <div class="mod-grid">
    <div class="mod-box steps"><h4>Étapes</h4><ol>{steps}</ol></div>
    <div class="mod-box phrases"><h4>Phrases</h4><ul>{phrases}</ul></div>
    <div class="mod-box limits"><h4>Limites</h4><ul>{limits}</ul></div>
  </div>
</section>""")
    amb_rows = "".join(
        f"<tr><td>{_esc(a)}</td><td>{_esc(b)}</td><td><code>{_esc(c)}</code></td></tr>"
        for a, b, c in AMBIANCES
    )
    css = css_pdf_bundle() + """
.tuto-hero { text-align:center; padding:2rem 1rem; }
.tuto-hero h1 { font-size:2rem; color:var(--accent); }
.tuto-nav { display:flex; flex-wrap:wrap; gap:0.4rem; margin:1rem 0; }
.tuto-nav a { background:var(--panel); border:1px solid var(--border); padding:0.35rem 0.6rem;
  border-radius:6px; color:var(--accent); text-decoration:none; font-size:0.75rem; }
figure.shot { margin:0.75rem 0; }
figure.shot img { width:100%; border-radius:8px; border:1px solid var(--border); }
figure.shot figcaption { font-size:0.7rem; color:var(--muted); margin-top:0.25rem; }
.module { margin:1.5rem 0; padding:1rem; background:var(--panel); border-radius:10px;
  border:1px solid var(--border); page-break-inside:avoid; }
.mod-head { display:flex; gap:0.75rem; align-items:center; margin-bottom:0.5rem; }
.mod-icon { font-size:2rem; }
.mod-group { font-size:0.72rem; color:var(--muted); }
.mod-summary { font-size:0.85rem; color:var(--text); margin-bottom:0.5rem; }
.mod-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:0.5rem; }
.mod-box { background:var(--bg); border-radius:6px; padding:0.5rem; font-size:0.72rem; }
.mod-box h4 { margin:0 0 0.35rem; color:var(--accent); font-size:0.75rem; }
.mod-box.limits { border-left:3px solid #f59e0b; }
.phrase { color:var(--accent); font-style:italic; }
.split-2 { display:grid; grid-template-columns:1fr 1fr; gap:1rem; }
@media (max-width:900px) { .mod-grid, .split-2 { grid-template-columns:1fr; } }
"""
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8"/>
  <title>Gaia-Opal — Tutoriel de fonctionnement</title>
  <style>{css}</style>
</head>
<body>
<div class="page slide-cover">
  <div class="tuto-hero">
    <h1>🧊 Tutoriel de fonctionnement</h1>
    <p class="cover-sub">Gaia-Opal v1.2 — mode simple · expert · 21 modules · screens inclus</p>
    <span class="cover-pill">Trust=0 · Offline-first · Français</span>
  </div>
</div>

<div class="page slide">
  <h2>1. Démarrage rapide</h2>
  <table>
    <tr><th>Action</th><th>Commande</th></tr>
    <tr><td>Mode simple</td><td><code>Lancer-GaiaOpal-Mode-Simple.bat</code></td></tr>
    <tr><td>Mode expert</td><td><code>Lancer-GaiaOpal-Mode-Expert.bat</code></td></tr>
    <tr><td>Avec Ollama</td><td><code>Lancer-GaiaOpal-Avec-Ollama.bat</code></td></tr>
  </table>
  <figure class="shot">
    <img src="screenshots/01-fenetre-mode-simple.png" alt="Mode simple"/>
    <figcaption>Fenêtre mode simple — chat + média</figcaption>
  </figure>
</div>

<div class="page slide">
  <h2>2. Mode simple — le chat</h2>
  <div class="split-2">
    <figure class="shot">
      <img src="screenshots/02-mode-simple-conversation.png" alt="Conversation"/>
      <figcaption>Bulles Vous · Réflexion · Ga-ia</figcaption>
    </figure>
    <div>
      <h3>Anatomie</h3>
      <ul>
        <li><strong>Ambiances</strong> — suggestions adaptées</li>
        <li><strong>Chat</strong> — langage naturel</li>
        <li><strong>Média</strong> — caméra + micro</li>
        <li><strong>Mode expert</strong> — 21 modules</li>
      </ul>
    </div>
  </div>
</div>

<div class="page slide">
  <h2>3. Ambiances compagnon vivant</h2>
  <figure class="shot">
    <img src="../validation/screenshots/cube-voice-image.png" alt="Ambiance"/>
    <figcaption>Ambiance Voix &amp; images — suggestions dynamiques</figcaption>
  </figure>
  <table>
    <tr><th>Ambiance</th><th>Usage</th><th>Modules</th></tr>
    {amb_rows}
  </table>
</div>

<div class="page slide">
  <h2>4. Mode expert</h2>
  <div class="split-2">
    <figure class="shot">
      <img src="screenshots/04-fenetre-mode-expert.png" alt="Expert"/>
      <figcaption>Sidebar 5 groupes + colonne état</figcaption>
    </figure>
    <figure class="shot">
      <img src="screenshots/05-mode-expert-reseau.png" alt="Réseau"/>
      <figcaption>Exemple — module Réseau</figcaption>
    </figure>
  </div>
</div>

<div class="page slide">
  <h2>5. Les 21 modules</h2>
  <nav class="tuto-nav">
    {''.join(f'<a href="#mod-{_esc(m.app_id)}">{m.icon} {_esc(m.title)}</a>' for m in modules)}
  </nav>
</div>

{''.join(mod_sections)}

<div class="page slide">
  <h2>6. Trust &amp; sécurité</h2>
  <figure class="shot">
    <img src="screenshots/03-mode-simple-autopilot.png" alt="Autopilot"/>
    <figcaption>Mode autonome — à activer consciemment</figcaption>
  </figure>
  <ul>
    <li><strong>Trust=0</strong> — confirmations mail, Wi-Fi, deploy</li>
    <li><strong>Autopilot ON</strong> — Trust=1, supervision recommandée</li>
    <li><strong>Kill-switch</strong> — arrêt d'urgence</li>
  </ul>
</div>

<div class="page slide-end">
  <strong>Ga-ia est prête — explorez module par module 🧊</strong>
  <span>docs/tuto/TUTO-FONCTIONNEMENT.md</span>
</div>
</body>
</html>"""


def main() -> int:
    md = build_markdown()
    OUT_MD.write_text(md, encoding="utf-8")
    print(f"OK MD: {OUT_MD} ({len(md)} bytes)")

    html_doc = build_html_doc()
    OUT_HTML.write_text(html_doc, encoding="utf-8")
    pages = html_doc.count('class="page')
    mods = html_doc.count('class="module"')
    print(f"OK HTML: {OUT_HTML} (~{pages} pages, {mods} modules)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
