#!/usr/bin/env python3
"""Génère docs/presentation/tuto-modes.html — tutoriel pas à pas (PDF)."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "presentation" / "tuto-modes.html"
IMG = "../tuto/screenshots"

CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
:root { --teal:#0f766e; --teal-d:#115e59; --ink:#0f172a; --muted:#5b6b7c; --line:#e2e8f0; --paper:#fff; --green:#ecfdf5; }
* { box-sizing:border-box; margin:0; padding:0; }
body { font-family:'Inter',system-ui,sans-serif; background:#f1f5f9; color:var(--ink); font-size:9.5pt; line-height:1.45; }
.page { background:var(--paper); max-width:210mm; margin:0 auto 1rem; page-break-after:always; overflow:hidden; box-shadow:0 4px 24px rgba(0,0,0,.08); }
.page-cover { min-height:277mm; background:linear-gradient(155deg,#0f766e,#134e4a); color:#fff; padding:22mm 20mm; display:flex; flex-direction:column; }
.page-cover .tag { font-size:.7rem; text-transform:uppercase; letter-spacing:.12em; opacity:.85; }
.page-cover h1 { font-size:1.85rem; margin:1.5rem 0 .75rem; line-height:1.2; }
.page-cover .sub { font-size:1rem; opacity:.92; max-width:34em; }
.page-cover .steps-preview { margin-top:auto; display:grid; grid-template-columns:repeat(5,1fr); gap:.4rem; }
.sp { background:rgba(255,255,255,.12); border:1px solid rgba(255,255,255,.2); border-radius:8px; padding:.5rem; text-align:center; font-size:.65rem; }
.sp strong { display:block; font-size:1.1rem; margin-bottom:.15rem; }
.page-body { padding:14mm 16mm; min-height:277mm; }
h2 { color:var(--teal-d); font-size:1.2rem; margin:0 0 .35rem; border-bottom:2px solid #ccfbf1; padding-bottom:.25rem; }
h3 { font-size:.92rem; color:var(--teal); margin:1rem 0 .35rem; }
.lead { color:var(--muted); margin-bottom:.75rem; font-size:.88rem; }
ol.steps { margin:.5rem 0 .75rem 1.2rem; }
ol.steps > li { margin:.35rem 0; padding-left:.2rem; }
ol.steps > li::marker { color:var(--teal); font-weight:700; }
.result { background:var(--green); border:1px solid #a7f3d0; border-radius:6px; padding:.45rem .65rem; font-size:.82rem; color:#065f46; margin:.5rem 0; }
.result strong { color:#047857; }
.tip { background:#fffbeb; border-left:3px solid #f59e0b; padding:.4rem .6rem; font-size:.82rem; color:#92400e; margin:.5rem 0; }
table { width:100%; border-collapse:collapse; font-size:.8rem; margin:.5rem 0; }
th, td { border:1px solid var(--line); padding:.35rem .45rem; text-align:left; vertical-align:top; }
th { background:#f0fdfa; color:var(--teal-d); font-weight:600; }
.two { display:grid; grid-template-columns:1fr 1fr; gap:.75rem; }
.bubble-legend { display:grid; grid-template-columns:repeat(3,1fr); gap:.4rem; margin:.5rem 0; }
.bl { border-radius:6px; padding:.35rem .5rem; font-size:.72rem; text-align:center; }
.bl-user { background:#dbeafe; color:#1e40af; }
.bl-thought { background:#f1f5f9; color:#475569; font-style:italic; }
.bl-agent { background:#d1fae5; color:#065f46; }
.phrase-grid { display:grid; grid-template-columns:1fr 1fr; gap:.35rem; }
.phrase { background:#f8fafc; border:1px solid var(--line); border-radius:5px; padding:.3rem .45rem; font-size:.78rem; }
.footer-note { margin-top:1rem; font-size:.72rem; color:var(--muted); text-align:center; }
.figure { margin:.6rem 0 .75rem; text-align:center; }
.figure img { width:100%; max-height:105mm; object-fit:contain; border:1px solid var(--line); border-radius:8px; box-shadow:0 2px 14px rgba(15,23,42,.1); }
.figure figcaption { font-size:.72rem; color:var(--muted); margin-top:.3rem; font-style:italic; }
.page-shot .page-body { padding:12mm 14mm; }
.page-shot h2 { margin-bottom:.25rem; }
@media print { body{background:#fff;} .page{box-shadow:none;margin:0;max-width:none;} *{-webkit-print-color-adjust:exact!important;print-color-adjust:exact!important;} }
@page { size:A4; margin:0; }
"""

PAGES = f"""
<div class="page page-cover">
  <div class="tag">Gaia-Opal v1.2 · Guide pas à pas</div>
  <h1>Tutoriel d'utilisation<br>Mode simple &amp; Mode expert</h1>
  <p class="sub">De l'installation à l'utilisation quotidienne — parlez à Ga-ia en français, sans code. Captures d'écran réelles de l'application.</p>
  <div class="steps-preview">
    <div class="sp"><strong>1–4</strong>Lancement</div>
    <div class="sp"><strong>5–9</strong>Chat</div>
    <div class="sp"><strong>10–15</strong>Média</div>
    <div class="sp"><strong>16–19</strong>Autopilot</div>
    <div class="sp"><strong>20–23</strong>Expert</div>
  </div>
  <p style="margin-top:2rem;font-size:.8rem;opacity:.8;">Document de formation · Août 2026 · Trust=0 · Offline-first</p>
</div>

<div class="page page-body page-shot">
  <h2>Capture — Mode simple (accueil)</h2>
  <p class="lead">Étapes 1 à 4 · Fenêtre Gaia-Opal au démarrage.</p>
  <figure class="figure">
    <img src="{IMG}/01-fenetre-mode-simple.png" alt="Gaia-Opal mode simple"/>
    <figcaption>Chat Ga-ia à gauche · panneau Caméra &amp; Micro à droite · suggestions en bas</figcaption>
  </figure>
  <ol class="steps">
    <li>Double-cliquez <strong>Lancer-GaiaOpal.bat</strong>.</li>
    <li>Lisez le message de bienvenue de Ga-ia.</li>
    <li>Repérez <strong>Mode autonome</strong> et <strong>⚙ Mode expert</strong> en haut.</li>
    <li>Cliquez une suggestion ou tapez dans le champ en bas.</li>
  </ol>
</div>

<div class="page page-body page-shot">
  <h2>Capture — Conversation chat</h2>
  <p class="lead">Étapes 5 à 9 · Bulles Vous, Réflexion, Ga-ia.</p>
  <figure class="figure">
    <img src="{IMG}/02-mode-simple-conversation.png" alt="Conversation mode simple"/>
    <figcaption>Exemple : création d'image — réflexion puis réponse en français simple</figcaption>
  </figure>
  <div class="bubble-legend">
    <div class="bl bl-user"><strong>Vous</strong><br>Bleue</div>
    <div class="bl bl-thought"><strong>Réflexion</strong><br>Grise</div>
    <div class="bl bl-agent"><strong>Ga-ia</strong><br>Verte</div>
  </div>
  <p style="margin-top:.5rem;font-size:.82rem;">Essayez aussi : <em>« Génère un objet 3D : une tasse »</em> · <em>« Montre mon agenda »</em></p>
</div>

<div class="page page-body page-shot">
  <h2>Capture — Caméra, micro &amp; Autopilot</h2>
  <p class="lead">Étapes 10 à 19 · Panneau média et mode autonome.</p>
  <figure class="figure">
    <img src="{IMG}/01-fenetre-mode-simple.png" alt="Panneau média"/>
    <figcaption>Panneau 📷 Caméra &amp; 🎤 Micro — listes déroulantes et boutons d'activation</figcaption>
  </figure>
  <table>
    <tr><th>Action</th><th>Phrase ou clic</th></tr>
    <tr><td>Activer caméra</td><td>📷 Activer la caméra · <em>« Montre ma caméra »</em></td></tr>
    <tr><td>Activer micro</td><td>🎤 Activer le micro · <em>« Active le micro »</em></td></tr>
    <tr><td>Masquer panneau</td><td>Bouton <strong>Masquer</strong></td></tr>
  </table>
  <figure class="figure" style="margin-top:.5rem;">
    <img src="{IMG}/03-mode-simple-autopilot.png" alt="Mode autonome"/>
    <figcaption>☑ Mode autonome coché — Autopilot traite vos objectifs</figcaption>
  </figure>
</div>

<div class="page page-body page-shot">
  <h2>Capture — Mode expert</h2>
  <p class="lead">Étapes 20 à 23 · Sidebar 5 groupes + colonne d'état.</p>
  <figure class="figure">
    <img src="{IMG}/04-fenetre-mode-expert.png" alt="Mode expert"/>
    <figcaption>Sidebar regroupée · Chat technique · état système à droite</figcaption>
  </figure>
  <table>
    <tr><th>Groupe</th><th>Modules</th></tr>
    <tr><td>💬 Parler &amp; Créer</td><td>Chat, Rêves, 3D, Voix</td></tr>
    <tr><td>📅 Quotidien</td><td>Agenda, Courriel, Fichiers, Réseau</td></tr>
    <tr><td>🏠 Environnement</td><td>Maison, Sense, World, Vision</td></tr>
    <tr><td>🚀 Agent &amp; Ops</td><td>Autopilot, Skills, Fleet, Deploy</td></tr>
    <tr><td>🔧 Technique</td><td>Terminal, Code Graph, Santé, GitHub</td></tr>
  </table>
  <p style="font-size:.82rem;margin-top:.4rem;">Retour : <strong>🧊 Interface simple</strong> en bas de la sidebar.</p>
</div>

<div class="page page-body page-shot">
  <h2>Capture — Module Réseau (exemple)</h2>
  <p class="lead">Étape 22 · Wi-Fi et Bluetooth en mode expert.</p>
  <figure class="figure">
    <img src="{IMG}/05-mode-expert-reseau.png" alt="Module Réseau"/>
    <figcaption>🌐 Réseau — Scanner · Connecter · Trust=0</figcaption>
  </figure>
  <ol class="steps">
    <li>Cliquez <strong>🌐 Réseau</strong> dans Quotidien.</li>
    <li>Onglet <strong>Wi-Fi</strong> → <strong>Scanner</strong>.</li>
    <li>Sélectionnez un réseau → <strong>Connecter</strong>.</li>
  </ol>
</div>

<div class="page page-body">
  <h2>Annexes — Phrases, scénarios, dépannage</h2>

  <h3>Phrases utiles</h3>
  <table>
    <tr><th>Vous dites…</th><th>Effet</th></tr>
    <tr><td>« Crée une image de… »</td><td>Génération d'image</td></tr>
    <tr><td>« Objet 3D : … »</td><td>Export STL</td></tr>
    <tr><td>« Montre ma caméra »</td><td>Active la webcam</td></tr>
    <tr><td>« Scanne le Wi-Fi »</td><td>Liste les réseaux</td></tr>
    <tr><td>« Mon agenda »</td><td>Synthèse agenda</td></tr>
    <tr><td>« Mode autonome »</td><td>Active Autopilot</td></tr>
  </table>

  <h3>Scénario matinée</h3>
  <ol class="steps">
    <li>Lancer <strong>Lancer-GaiaOpal.bat</strong></li>
    <li><em>« Qu'ai-je prévu aujourd'hui ? »</em></li>
    <li><em>« Ajoute un rappel à 15h »</em></li>
    <li><em>« Scanne le Wi-Fi »</em> si besoin</li>
  </ol>

  <h3>Dépannage</h3>
  <table>
    <tr><th>Problème</th><th>Solution</th></tr>
    <tr><td>Pas de fenêtre</td><td>Python 3.11 + PyQt6 · relancer le .bat</td></tr>
    <tr><td>Réponses limitées</td><td>Installer Ollama · Lancer-GaiaOpal-Avec-Ollama.bat</td></tr>
    <tr><td>Caméra absente</td><td>Fermer autres apps · changer de caméra</td></tr>
    <tr><td>Action bloquée</td><td>Confirmer la boîte de dialogue (Trust=0)</td></tr>
    <tr><td>Trop compliqué</td><td>🧊 Interface simple</td></tr>
  </table>

  <h3>Régénérer les captures</h3>
  <p style="font-size:.82rem;"><code>scripts\\Capture-Tuto-Screenshots.bat</code> puis <code>scripts\\Build-Tuto-Modes-HTML.bat</code></p>

  <h3>Récapitulatif — 10 étapes</h3>
  <ol class="steps">
    <li>Lancer Gaia-Opal</li>
    <li>Lire le message de bienvenue</li>
    <li>Cliquer une suggestion ou taper une question</li>
    <li>Observer Réflexion → Réponse</li>
    <li>Activer caméra ou micro</li>
    <li>Cocher Mode autonome si besoin</li>
    <li>Décrire un objectif en français</li>
    <li>⚙ Mode expert pour les modules avancés</li>
    <li>Naviguer les 5 groupes</li>
    <li>🧊 Interface simple pour revenir</li>
  </ol>
  <p class="footer-note">Gaia-Opal v1.2 · docs/tuto/MODE-NOVICE.md · Trust=0 · Offline-first</p>
</div>
"""


def main() -> None:
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Gaia-Opal — Tutoriel pas à pas</title>
  <style>{CSS}</style>
</head>
<body>
{PAGES}
</body>
</html>"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"OK: {OUT} ({len(html)} bytes)")


if __name__ == "__main__":
    main()
