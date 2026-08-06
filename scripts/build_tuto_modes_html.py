#!/usr/bin/env python3
"""Génère docs/presentation/tuto-modes.html — tutoriel pas à pas (PDF)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from presentation_theme import css_pdf_bundle  # noqa: E402

OUT = ROOT / "docs" / "presentation" / "tuto-modes.html"
IMG = "../tuto/screenshots"

CSS = css_pdf_bundle() + r"""
h3 { font-size: .92rem; color: var(--accent); margin: 1rem 0 .35rem; font-weight: 600; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: .75rem; }
.phrase-grid { display: grid; grid-template-columns: 1fr 1fr; gap: .35rem; }
.page-shot .page-body { padding: 12mm 14mm; }
.page-shot h2 { margin-bottom: .25rem; }
.steps-preview { grid-template-columns: repeat(5, 1fr); }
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
