#!/usr/bin/env python3
"""Génère docs/presentation/tuto-modes.html — tutoriel pas à pas (PDF)."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "presentation" / "tuto-modes.html"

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
@media print { body{background:#fff;} .page{box-shadow:none;margin:0;max-width:none;} *{-webkit-print-color-adjust:exact!important;print-color-adjust:exact!important;} }
@page { size:A4; margin:0; }
"""

PAGES = """
<div class="page page-cover">
  <div class="tag">Gaia-Opal v1.2 · Guide pas à pas</div>
  <h1>Tutoriel d'utilisation<br>Mode simple &amp; Mode expert</h1>
  <p class="sub">De l'installation à l'utilisation quotidienne — parlez à Ga-ia en français, sans code. Ce guide couvre le chat, la caméra, le micro, le mode autonome et les 21 modules.</p>
  <div class="steps-preview">
    <div class="sp"><strong>1–4</strong>Lancement</div>
    <div class="sp"><strong>5–9</strong>Chat</div>
    <div class="sp"><strong>10–15</strong>Média</div>
    <div class="sp"><strong>16–19</strong>Autopilot</div>
    <div class="sp"><strong>20–23</strong>Expert</div>
  </div>
  <p style="margin-top:2rem;font-size:.8rem;opacity:.8;">Document de formation · Août 2026 · Trust=0 · Offline-first</p>
</div>

<div class="page page-body">
  <h2>Partie 1 — Premier lancement</h2>
  <p class="lead">Étapes 1 à 4 · Ouvrir Gaia-Opal et envoyer votre premier message.</p>

  <h3>Étape 1 — Ouvrir Gaia-Opal</h3>
  <ol class="steps">
    <li>Allez dans le dossier <strong>Gaia-Supervisor</strong>.</li>
    <li>Double-cliquez sur <strong>Lancer-GaiaOpal.bat</strong>.</li>
    <li>Attendez l'ouverture de la fenêtre.</li>
  </ol>
  <div class="result"><strong>Résultat :</strong> écran sombre avec <strong>Ga-ia</strong> au centre — c'est le <strong>mode simple</strong>.</div>

  <h3>Étape 2 — Repérer l'écran</h3>
  <table>
    <tr><th>Zone</th><th>Rôle</th></tr>
    <tr><td>Chat (gauche)</td><td>Parler à Ga-ia, lire les réponses</td></tr>
    <tr><td>Caméra &amp; Micro (droite)</td><td>Aperçu caméra, niveau du micro</td></tr>
    <tr><td>En-tête</td><td>Mode autonome · ⚙ Mode expert</td></tr>
  </table>
  <div class="tip">En mode simple, la sidebar et la colonne d'état sont masquées — c'est normal.</div>

  <h3>Étape 3 — Message de bienvenue</h3>
  <p>Ga-ia explique ce qu'elle peut faire (images, 3D, agenda, caméra, mode autonome). Lisez ce message.</p>

  <h3>Étape 4 — Première suggestion</h3>
  <ol class="steps">
    <li>Cliquez sur <strong>« Que peux-tu faire pour moi ? »</strong> sous le chat.</li>
    <li>Observez : bulle <strong>Vous</strong> → <strong>Réflexion</strong> → <strong>Ga-ia</strong>.</li>
  </ol>
  <div class="result"><strong>Résultat :</strong> réponse en français simple, sans code ni JSON.</div>
</div>

<div class="page page-body">
  <h2>Partie 2 — Converser avec Ga-ia</h2>
  <p class="lead">Étapes 5 à 9 · Poser des questions et créer du contenu.</p>

  <h3>Étape 5 — Question libre</h3>
  <ol class="steps">
    <li>Cliquez dans <em>« Décrivez ce que vous voulez… »</em>.</li>
    <li>Tapez : <strong>« Qu'ai-je prévu aujourd'hui ? »</strong></li>
    <li>Appuyez sur <strong>Entrée</strong> ou <strong>Envoyer</strong>.</li>
  </ol>

  <h3>Étape 6 — Les bulles</h3>
  <div class="bubble-legend">
    <div class="bl bl-user"><strong>Vous</strong><br>Bleue — votre message</div>
    <div class="bl bl-thought"><strong>Réflexion</strong><br>Grise — analyse</div>
    <div class="bl bl-agent"><strong>Ga-ia</strong><br>Verte — réponse</div>
  </div>
  <p style="font-size:.8rem;color:var(--muted);">Orange = Action confirmée · Rouge = Erreur (Oups)</p>

  <h3>Étape 7 — Créer une image</h3>
  <ol class="steps">
    <li>Tapez : <strong>« Crée une image d'un coucher de soleil sur la mer »</strong></li>
    <li>Lisez la Réflexion puis la réponse Ga-ia.</li>
  </ol>
  <div class="result"><strong>Résultat :</strong> image enregistrée dans vos dossiers Gaia.</div>

  <h3>Étape 8 — Objet 3D</h3>
  <p>Tapez : <strong>« Génère un objet 3D : une tasse »</strong> — validez si une confirmation Trust=0 apparaît.</p>

  <h3>Étape 9 — Agenda</h3>
  <p>Tapez : <strong>« Montre mon agenda »</strong> — Ga-ia résume sans ouvrir le module.</p>
</div>

<div class="page page-body">
  <h2>Partie 3 — Caméra et micro</h2>
  <p class="lead">Étapes 10 à 15 · Panneau média à droite ou commandes en langage naturel.</p>

  <div class="two">
    <div>
      <h3>Étape 10 — Caméra (bouton)</h3>
      <ol class="steps">
        <li>Choisissez la caméra dans la liste.</li>
        <li>Cliquez <strong>📷 Activer la caméra</strong>.</li>
        <li>L'aperçu live s'affiche.</li>
      </ol>
    </div>
    <div>
      <h3>Étape 11 — Caméra (chat)</h3>
      <ol class="steps">
        <li>Tapez : <strong>« Montre ma caméra »</strong></li>
        <li>Bulle Action : panneau à droite activé.</li>
      </ol>
    </div>
  </div>

  <h3>Étape 12 — Micro</h3>
  <ol class="steps">
    <li>Cliquez <strong>🎤 Activer le micro</strong> — barres vertes quand vous parlez.</li>
    <li>Ou tapez : <strong>« Active le micro »</strong>.</li>
    <li><strong>🔇 Couper le son</strong> = muet sans éteindre le micro.</li>
  </ol>

  <h3>Étapes 13 à 15 — Options</h3>
  <table>
    <tr><th>Action</th><th>Comment</th></tr>
    <tr><td>Basculer vue</td><td>Bouton <strong>↔ Caméra / Micro</strong></td></tr>
    <tr><td>Masquer le panneau</td><td>Bouton <strong>Masquer</strong> / <strong>Afficher</strong></td></tr>
    <tr><td>Éteindre la caméra</td><td>*« Cache la caméra »* dans le chat</td></tr>
    <tr><td>Changer d'appareil</td><td>Listes déroulantes sous l'aperçu</td></tr>
  </table>
</div>

<div class="page page-body">
  <h2>Partie 4 — Mode autonome (Autopilot)</h2>
  <p class="lead">Étapes 16 à 19 · Ga-ia exécute une file d'objectifs pour vous.</p>

  <h3>Étape 16 — Activer</h3>
  <ol class="steps">
    <li>Cochez <strong>☑ Mode autonome</strong> en haut du chat.</li>
    <li>Une bulle Action confirme l'activation.</li>
  </ol>

  <h3>Étape 17 — Par le chat</h3>
  <div class="phrase-grid">
    <div class="phrase">« Active le mode autonome »</div>
    <div class="phrase">« Autopilot on »</div>
    <div class="phrase">« Arrête l'autopilot »</div>
    <div class="phrase">« Autopilot off »</div>
  </div>

  <h3>Étape 18 — Donner un objectif</h3>
  <p>Avec le mode autonome activé, décrivez : <em>« Génère une image d'un dragon puis enregistre-la »</em> ou <em>« Scanne le Wi-Fi »</em>.</p>
  <div class="tip">Réseau, mail et déploiement demandent encore votre confirmation (Trust=0).</div>

  <h3>Étape 19 — Arrêt d'urgence</h3>
  <ol class="steps">
    <li>Décochez <strong>Mode autonome</strong> immédiatement.</li>
    <li>Ou tapez <strong>« Arrête l'autopilot »</strong>.</li>
    <li>Mode expert → Autopilot → <strong>Kill</strong>.</li>
  </ol>
</div>

<div class="page page-body">
  <h2>Partie 5 — Mode expert</h2>
  <p class="lead">Étapes 20 à 23 · Accéder aux 21 modules organisés.</p>

  <h3>Étape 20 — Ouvrir le mode expert</h3>
  <ol class="steps">
    <li>Cliquez <strong>⚙ Mode expert</strong> en haut à droite.</li>
    <li>La sidebar gauche et la colonne d'état réapparaissent.</li>
  </ol>

  <h3>Étape 21 — Les 5 groupes</h3>
  <table>
    <tr><th>Groupe</th><th>Modules</th></tr>
    <tr><td>💬 Parler &amp; Créer</td><td>Chat, Rêves, 3D, Voix</td></tr>
    <tr><td>📅 Quotidien</td><td>Agenda, Courriel, Fichiers, Réseau</td></tr>
    <tr><td>🏠 Environnement</td><td>Maison, Sense, World, Vision</td></tr>
    <tr><td>🚀 Agent &amp; Ops</td><td>Autopilot, Skills, Fleet, Deploy</td></tr>
    <tr><td>🔧 Technique</td><td>Terminal, Code Graph, Santé, GitHub</td></tr>
  </table>

  <h3>Étape 22 — Exemple Réseau Wi-Fi</h3>
  <ol class="steps">
    <li>Cliquez <strong>🌐 Réseau</strong> dans Quotidien.</li>
    <li><strong>Scanner</strong> → sélectionnez un réseau → <strong>Connecter</strong>.</li>
    <li>Entrez le mot de passe si demandé.</li>
  </ol>

  <h3>Étape 23 — Retour mode simple</h3>
  <p>En bas de la sidebar : <strong>🧊 Interface simple</strong>. Votre choix est mémorisé au prochain lancement.</p>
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
