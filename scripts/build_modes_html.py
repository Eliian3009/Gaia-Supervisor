#!/usr/bin/env python3
"""Génère docs/presentation/modes-novice-expert.html — PDF mode simple / expert."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from presentation_theme import css_pdf_bundle  # noqa: E402

OUT = ROOT / "docs" / "presentation" / "modes-novice-expert.html"

CSS = css_pdf_bundle() + r"""
.wf-toggle { color: #94a3b8; font-size: .58rem; }
.wf-chips { display: flex; flex-wrap: wrap; gap: 3px; margin-top: auto; }
.wf-input-row { display: flex; gap: 4px; margin-top: 4px; }
.wf-input { flex: 1; background: #0f172a; border: 1px solid #2a3548; border-radius: 4px; padding: 4px; color: #64748b; }
.wf-media-title { color: #e2e8f0; font-weight: 600; font-size: .6rem; }
.wf-mic-bars { display: flex; gap: 2px; align-items: flex-end; justify-content: center; height: 60px; padding: 8px; }
.bar { width: 6px; background: #0d9488; border-radius: 2px; }
.wf-btns { display: flex; flex-wrap: wrap; gap: 3px; }
.wf-mbtn { background: #1e293b; border: 1px solid #2a3548; color: #94a3b8; border-radius: 4px; padding: 2px 5px; font-size: .5rem; }
.wf-main { padding: 12px; color: #64748b; display: flex; align-items: center; justify-content: center; }
"""

BODY = """
<section class="page page-cover">
  <div class="tag">Gaia-Opal v1.2 · Interface friendly</div>
  <h1>Mode simple &amp; Mode expert</h1>
  <p class="sub">Une interface pour tous — chat type ChatGPT en mode simple, 21 modules organisés en mode expert. Langage courant, sans code.</p>
  <div class="kpis">
    <div class="kpi"><strong>Mode simple</strong><span>Chat unique</span></div>
    <div class="kpi"><strong>Caméra &amp; micro</strong><span>Intégrés</span></div>
    <div class="kpi"><strong>Mode expert</strong><span>5 groupes</span></div>
  </div>
  <p style="margin-top:auto;font-size:.78rem;opacity:.75">Document de présentation · Août 2026</p>
</section>

<section class="page page-body">
  <h2>Deux modes, une application</h2>
  <p class="lead">Au démarrage, Gaia-Opal s'ouvre en <strong>mode simple</strong> : une seule page de conversation. Passez en <strong>mode expert</strong> pour accéder aux 21 modules, regroupés par domaine.</p>
  <div class="compare">
    <div class="card">
      <h3>🧊 Mode simple (défaut)</h3>
      <ul>
        <li>Interface type ChatGPT / DeepSeek</li>
        <li>Bulles : Vous → Réflexion → Réponse</li>
        <li>Aucun code affiché</li>
        <li>Caméra et micro à droite</li>
        <li>Autopilot activable en un clic</li>
        <li>Sidebar masquée</li>
      </ul>
    </div>
    <div class="card">
      <h3>⚙ Mode expert</h3>
      <ul>
        <li>21 modules en 5 groupes</li>
        <li>Parler &amp; Créer · Quotidien</li>
        <li>Environnement · Agent &amp; Ops</li>
        <li>Technique</li>
        <li>Retour « Interface simple » en 1 clic</li>
        <li>Colonne statut visible</li>
      </ul>
    </div>
  </div>
  <div class="flow">
    <div class="step"><div class="num">1</div><p><strong>Ouvrir Gaia</strong><br>Mode simple par défaut</p></div>
    <div class="step"><div class="num">2</div><p><strong>Parler à Ga-ia</strong><br>En langage courant</p></div>
    <div class="step"><div class="num">3</div><p><strong>Expert si besoin</strong><br>Bouton ⚙ en haut</p></div>
  </div>
</section>

<section class="page page-body">
  <h2>Mode simple — Interface chat</h2>
  <p class="lead">Plein écran conversationnel. Ga-ia affiche d'abord sa <em>réflexion</em> (ce qu'elle a compris), puis sa <em>réponse</em> en français simple.</p>
  <div class="wf-novice">
    <div class="wf-chat">
      <div class="wf-head"><span>🧊 Ga-ia</span><span class="wf-toggle">☑ Mode autonome &nbsp; ⚙ Mode expert</span></div>
      <div class="bubble b-user">Crée une image d'un chat sur la lune</div>
      <div class="bubble b-thought">Réflexion — Vous voulez créer une image, je lance la génération.</div>
      <div class="bubble b-agent">C'est fait ! Votre image a été créée. Vous la trouverez dans vos dossiers Gaia.</div>
      <div class="wf-chips">
        <span class="chip">Que peux-tu faire ?</span>
        <span class="chip">Crée une image…</span>
        <span class="chip">Montre ma caméra</span>
      </div>
      <div class="wf-input-row"><div class="wf-input">Décrivez ce que vous voulez…</div><div class="wf-send">Envoyer</div></div>
    </div>
    <div class="wf-media">
      <div class="wf-media-title">📷 Caméra &amp; 🎤 Micro</div>
      <div class="wf-preview">[ Aperçu caméra live ]</div>
      <div class="wf-btns">
        <span class="wf-mbtn">📷 Caméra active</span>
        <span class="wf-mbtn">🎤 Micro</span>
        <span class="wf-mbtn">↔ Switch</span>
        <span class="wf-mbtn">Masquer</span>
      </div>
    </div>
  </div>
</section>

<section class="page page-body">
  <h2>Caméra, micro &amp; Autopilot</h2>
  <p class="lead">Le panneau média à droite permet de voir la caméra, activer le micro (avec indicateur de niveau), couper le son ou masquer le panneau. Basculez entre vue caméra et micro.</p>
  <div class="compare">
    <div class="card">
      <h3>📷 Caméra</h3>
      <ul>
        <li>Liste des caméras détectées</li>
        <li>Aperçu vidéo en direct</li>
        <li>*« Montre la caméra »* en langage courant</li>
        <li>*« Cache la caméra »* pour masquer</li>
      </ul>
    </div>
    <div class="card">
      <h3>🎤 Micro</h3>
      <ul>
        <li>Activation en un clic</li>
        <li>Barres de niveau sonore</li>
        <li>Bouton couper le son</li>
        <li>Switch caméra ↔ micro</li>
      </ul>
    </div>
  </div>
  <div class="card" style="margin-top:1rem">
    <h3>🚀 Mode autonome (Autopilot)</h3>
    <ul>
      <li>Case à cocher <strong>Mode autonome</strong> dans l'en-tête</li>
      <li>Ou dites : <em>« Active l'autopilot »</em> / <em>« Arrête l'autopilot »</em></li>
      <li>Objectifs en français : <em>« Fais ceci pour moi : … »</em></li>
      <li>Trust=0 conservé — confirmations pour actions sensibles</li>
    </ul>
  </div>
  <div class="wf-media" style="margin-top:1rem;border-radius:10px;border:1px solid #334155">
    <div class="wf-media-title">Vue micro active</div>
    <div class="wf-mic-bars">
      <div class="bar" style="height:20px"></div><div class="bar" style="height:35px"></div>
      <div class="bar" style="height:50px"></div><div class="bar" style="height:30px"></div>
      <div class="bar" style="height:45px"></div><div class="bar" style="height:25px"></div>
      <div class="bar" style="height:40px"></div><div class="bar" style="height:55px"></div>
    </div>
    <p style="text-align:center;color:#94a3b8;font-size:.58rem;padding:4px">Micro actif — parlez</p>
  </div>
</section>

<section class="page page-body">
  <h2>Mode expert — Modules regroupés</h2>
  <p class="lead">Cliquez <strong>⚙ Mode expert</strong> pour afficher la sidebar avec 5 domaines. Le Cube disparaît ; les 20 autres modules restent accessibles.</p>
  <div class="wf-expert">
    <div class="wf-side">
      <div class="wf-grp">💬 Parler &amp; Créer</div>
      <div class="wf-nav on">💬 Chat</div>
      <div class="wf-nav">💭 Rêves</div>
      <div class="wf-nav">🧊 3D</div>
      <div class="wf-nav">🔊 Voix</div>
      <div class="wf-grp">📅 Quotidien</div>
      <div class="wf-nav">📋 Agenda</div>
      <div class="wf-nav">✉ Courriel</div>
      <div class="wf-grp">🚀 Agent &amp; Ops</div>
      <div class="wf-nav">🚀 Autopilot</div>
      <div style="margin-top:8px;color:#5eead4;font-size:.5rem">🧊 Interface simple</div>
    </div>
    <div class="wf-main">Module actif — panneau PyQt6</div>
  </div>
  <table style="width:100%;margin-top:1rem;border-collapse:collapse;font-size:.82rem">
    <tr style="background:#f1f5f9"><th style="text-align:left;padding:8px;border:1px solid var(--line)">Groupe</th><th style="text-align:left;padding:8px;border:1px solid var(--line)">Modules</th></tr>
    <tr><td style="padding:8px;border:1px solid var(--line)">💬 Parler &amp; Créer</td><td style="padding:8px;border:1px solid var(--line)">Chat, Rêves, 3D, Voix</td></tr>
    <tr><td style="padding:8px;border:1px solid var(--line)">📅 Quotidien</td><td style="padding:8px;border:1px solid var(--line)">Agenda, Courriel, Fichiers, Réseau</td></tr>
    <tr><td style="padding:8px;border:1px solid var(--line)">🏠 Environnement</td><td style="padding:8px;border:1px solid var(--line)">Maison, Sense, World, Vision</td></tr>
    <tr><td style="padding:8px;border:1px solid var(--line)">🚀 Agent &amp; Ops</td><td style="padding:8px;border:1px solid var(--line)">Autopilot, Skills, Fleet, Deploy</td></tr>
    <tr><td style="padding:8px;border:1px solid var(--line)">🔧 Technique</td><td style="padding:8px;border:1px solid var(--line)">Terminal, Code Graph, Santé, GitHub</td></tr>
  </table>
</section>

<section class="page page-body">
  <h2>Exemples — Langage courant</h2>
  <p class="lead">Dites simplement ce que vous voulez. Ga-ia comprend et répond sans afficher de code.</p>
  <div class="phrases">
    <div class="phrase">« Crée une image d'un coucher de soleil »</div>
    <div class="phrase">« Génère un objet 3D : une tasse »</div>
    <div class="phrase">« Montre ma caméra »</div>
    <div class="phrase">« Active le micro »</div>
    <div class="phrase">« Scanne le Wi-Fi »</div>
    <div class="phrase">« Montre mon agenda »</div>
    <div class="phrase">« Prépare un mail à Jean »</div>
    <div class="phrase">« Active le mode autonome »</div>
    <div class="phrase">« Que peux-tu faire pour moi ? »</div>
    <div class="phrase">« Écris un petit script pour renommer des fichiers »</div>
  </div>
  <div class="card" style="margin-top:1.5rem">
    <h3>📂 Fichiers &amp; lancement</h3>
    <ul>
      <li><strong>PDF :</strong> docs/presentation/exports/Gaia-Opal-Modes-Novice-Expert.pdf</li>
      <li><strong>HTML :</strong> docs/presentation/modes-novice-expert.html</li>
      <li><strong>Lancer :</strong> Lancer-GaiaOpal.bat</li>
      <li><strong>Roadmap :</strong> docs/ROADMAP-UI-NOVICE-EXPERT.md</li>
    </ul>
  </div>
</section>
"""


def main() -> None:
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <title>Gaia-Opal — Mode simple &amp; expert</title>
  <style>{CSS}</style>
</head>
<body>
{BODY}
</body>
</html>"""
    OUT.write_text(html, encoding="utf-8")
    print(f"OK: {OUT} ({len(html)} bytes)")


if __name__ == "__main__":
    main()
