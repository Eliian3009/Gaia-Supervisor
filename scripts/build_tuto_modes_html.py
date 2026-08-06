#!/usr/bin/env python3
"""Génère docs/presentation/tuto-modes.html — tutoriel friendly (PDF)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from presentation_theme import css_pdf_bundle  # noqa: E402

OUT = ROOT / "docs" / "presentation" / "tuto-modes.html"
IMG = "../tuto/screenshots"

PAGES = f"""
<!-- 1 · Couverture friendly -->
<div class="page hero-cover">
  <div class="hero-brand">
    <div class="hero-logo">🧊</div>
    <span>Gaia-Opal · Guide utilisateur</span>
  </div>
  <h1>Bienvenue dans<br>Ga-ia</h1>
  <p class="hero-sub">
    Votre compagnon local en français — sans code, sans jargon.
    Parlez naturellement, créez des images, gérez votre agenda,
    activez caméra et micro. Ce guide vous accompagne pas à pas.
  </p>
  <div class="hero-pills">
    <span class="pill accent">🌱 Mode simple par défaut</span>
    <span class="pill">💬 Chat en français</span>
    <span class="pill">📷 Caméra &amp; micro</span>
    <span class="pill">⚙ Mode expert optionnel</span>
    <span class="pill">🔒 Trust=0</span>
  </div>
  <div class="hero-footer">
    <div>v1.2 · Août 2026 · Offline-first</div>
    <div>Lancer-GaiaOpal-Mode-Simple.bat</div>
  </div>
</div>

<!-- 2 · Parcours en 5 étapes -->
<div class="page page-tuto">
  <div class="eyebrow">Vue d'ensemble</div>
  <h2>Votre parcours en 5 étapes</h2>
  <p class="lead">Pas besoin de tout lire d'un coup — suivez ces étapes dans l'ordre, à votre rythme.</p>
  <div class="journey">
    <div class="journey-item">
      <div class="ji-num">1</div>
      <span class="ji-icon">🚀</span>
      <strong>Lancer</strong>
      <span>Double-clic sur le .bat</span>
    </div>
    <div class="journey-item">
      <div class="ji-num">2</div>
      <span class="ji-icon">💬</span>
      <strong>Parler</strong>
      <span>Écrivez comme à un ami</span>
    </div>
    <div class="journey-item">
      <div class="ji-num">3</div>
      <span class="ji-icon">📷</span>
      <strong>Média</strong>
      <span>Caméra &amp; micro intégrés</span>
    </div>
    <div class="journey-item">
      <div class="ji-num">4</div>
      <span class="ji-icon">🤖</span>
      <strong>Autonome</strong>
      <span>Mode autopilot optionnel</span>
    </div>
    <div class="journey-item">
      <div class="ji-num">5</div>
      <span class="ji-icon">⚙</span>
      <strong>Expert</strong>
      <span>21 modules si besoin</span>
    </div>
  </div>
  <div class="mode-compare">
    <div class="mode-box simple">
      <h3>🧊 Mode simple (défaut)</h3>
      <ul>
        <li>Une seule page : le chat Ga-ia</li>
        <li>Pas de sidebar, pas de code</li>
        <li>Suggestions cliquables en bas</li>
        <li>Idéal pour débuter</li>
      </ul>
    </div>
    <div class="mode-box expert">
      <h3>⚙ Mode expert</h3>
      <ul>
        <li>21 modules en 5 groupes</li>
        <li>Réseau, agenda, terminal…</li>
        <li>Colonne d'état système</li>
        <li>Bouton « Interface simple » pour revenir</li>
      </ul>
    </div>
  </div>
  <div class="tip">💡 <strong>Astuce :</strong> restez en mode simple le temps d'apprendre. Passez en expert seulement quand vous en avez besoin.</div>
</div>

<!-- 3 · Démarrer -->
<div class="page page-tuto">
  <div class="eyebrow">Étape 1 · Lancement</div>
  <h2>Ouvrir Gaia-Opal</h2>
  <div class="split">
    <div>
      <div class="shot-frame">
        <img src="{IMG}/01-fenetre-mode-simple.png" alt="Accueil mode simple"/>
        <div class="shot-caption">Interface d'accueil — chat à gauche, média à droite</div>
      </div>
    </div>
    <div class="step-cards">
      <div class="step-card">
        <div class="sc-num">1</div>
        <div>
          <strong>Ouvrez le dossier Gaia-Supervisor</strong>
          <p>Chemin habituel : <code>Documents\\Gaia-Supervisor</code></p>
        </div>
      </div>
      <div class="step-card">
        <div class="sc-num">2</div>
        <div>
          <strong>Double-cliquez le lanceur</strong>
          <p><code>Lancer-GaiaOpal-Mode-Simple.bat</code></p>
        </div>
      </div>
      <div class="step-card">
        <div class="sc-num">3</div>
        <div>
          <strong>Lisez le message de Ga-ia</strong>
          <p>Ga-ia vous explique ce qu'elle peut faire pour vous.</p>
        </div>
      </div>
      <div class="step-card">
        <div class="sc-num">4</div>
        <div>
          <strong>Cliquez une suggestion</strong>
          <p>Ex. « Que peux-tu faire pour moi ? » sous le chat.</p>
        </div>
      </div>
      <div class="say-box">
        <div class="say-label">✨ Résultat attendu</div>
        <p>Une fenêtre sombre avec Ga-ia au centre — pas de liste de 21 apps sur le côté.</p>
      </div>
    </div>
  </div>
</div>

<!-- 4 · Conversation -->
<div class="page page-tuto">
  <div class="eyebrow">Étape 2 · Conversation</div>
  <h2>Parler à Ga-ia naturellement</h2>
  <div class="split split-wide">
    <div class="shot-frame">
      <img src="{IMG}/02-mode-simple-conversation.png" alt="Conversation"/>
      <div class="shot-caption">Bulles Vous → Réflexion → Ga-ia — aucun code affiché</div>
    </div>
    <div>
      <div class="bubble-legend" style="margin-bottom:0.65rem">
        <div class="bl bl-user"><strong>Vous</strong><br>Votre message</div>
        <div class="bl bl-thought"><strong>Réflexion</strong><br>Ce que Ga-ia comprend</div>
        <div class="bl bl-agent"><strong>Ga-ia</strong><br>La réponse simple</div>
      </div>
      <div class="step-card" style="margin-bottom:0.4rem">
        <div class="sc-num">✎</div>
        <div>
          <strong>Tapez en bas du chat</strong>
          <p>Champ « Décrivez ce que vous voulez… » puis Entrée ou Envoyer.</p>
        </div>
      </div>
      <div class="say-box">
        <div class="say-label">💬 Essayez ces phrases</div>
        <p>« Crée une image d'un coucher de soleil »<br>
        « Génère un objet 3D : une tasse »<br>
        « Montre mon agenda »</p>
      </div>
    </div>
  </div>
</div>

<!-- 5 · Phrases magiques -->
<div class="page page-tuto">
  <div class="eyebrow">Référence rapide</div>
  <h2>Ce que vous pouvez dire</h2>
  <p class="lead">Pas de commandes à mémoriser — parlez comme à un collègue bienveillant.</p>
  <div class="chips-friendly">
    <div class="chip-f"><em>« Que peux-tu faire ? »</em> — découvrir les capacités</div>
    <div class="chip-f"><em>« Crée une image de… »</em> — génération d'image</div>
    <div class="chip-f"><em>« Objet 3D : une lampe »</em> — export fichier STL</div>
    <div class="chip-f"><em>« Montre ma caméra »</em> — active la webcam</div>
    <div class="chip-f"><em>« Active le micro »</em> — niveau audio à droite</div>
    <div class="chip-f"><em>« Mon agenda »</em> — synthèse de votre journée</div>
    <div class="chip-f"><em>« Scanne le Wi-Fi »</em> — liste des réseaux</div>
    <div class="chip-f"><em>« Mode autonome »</em> — lance l'Autopilot</div>
  </div>
  <h3 style="margin-top:1rem;font-size:0.9rem;color:var(--accent-dark)">Scénario : une matinée type</h3>
  <div class="flow">
    <div class="step"><div class="num">☀</div><p><strong>Matin</strong><br>Lancer Gaia-Opal</p></div>
    <div class="step"><div class="num">📋</div><p><strong>Agenda</strong><br>« Qu'ai-je prévu ? »</p></div>
    <div class="step"><div class="num">🎨</div><p><strong>Créer</strong><br>« Une illustration… »</p></div>
  </div>
  <div class="result"><strong>Bon à savoir :</strong> si une action est sensible (réseau, mail), Gaia demande votre confirmation — c'est normal (Trust=0).</div>
</div>

<!-- 6 · Caméra & micro -->
<div class="page page-tuto">
  <div class="eyebrow">Étape 3 · Média</div>
  <h2>Caméra &amp; micro intégrés</h2>
  <div class="split">
    <div class="shot-frame">
      <img src="{IMG}/01-fenetre-mode-simple.png" alt="Panneau média"/>
      <div class="shot-caption">Panneau à droite — sans quitter le chat</div>
    </div>
    <div class="step-cards">
      <div class="step-card">
        <div class="sc-num">📷</div>
        <div><strong>Activer la caméra</strong><p>Bouton « Activer la caméra » ou dites « Montre ma caméra ».</p></div>
      </div>
      <div class="step-card">
        <div class="sc-num">🎤</div>
        <div><strong>Activer le micro</strong><p>Barres vertes quand vous parlez — ou « Active le micro ».</p></div>
      </div>
      <div class="step-card">
        <div class="sc-num">↔</div>
        <div><strong>Basculer la vue</strong><p>Bouton Caméra / Micro pour changer d'aperçu.</p></div>
      </div>
      <div class="step-card">
        <div class="sc-num">👁</div>
        <div><strong>Masquer le panneau</strong><p>Bouton Masquer — le chat prend plus de place.</p></div>
      </div>
    </div>
  </div>
</div>

<!-- 7 · Autopilot -->
<div class="page page-tuto">
  <div class="eyebrow">Étape 4 · Autonomie</div>
  <h2>Mode autonome (Autopilot)</h2>
  <div class="split split-wide">
    <div class="shot-frame">
      <img src="{IMG}/03-mode-simple-autopilot.png" alt="Mode autonome"/>
      <div class="shot-caption">Cochez « Mode autonome » en haut du chat</div>
    </div>
    <div class="step-cards">
      <div class="step-card">
        <div class="sc-num">☑</div>
        <div><strong>Activer</strong><p>Case « Mode autonome » ou dites « Active le mode autonome ».</p></div>
      </div>
      <div class="step-card">
        <div class="sc-num">🎯</div>
        <div><strong>Donner un objectif</strong><p>« Génère une image d'un dragon et enregistre-la »</p></div>
      </div>
      <div class="step-card">
        <div class="sc-num">⏹</div>
        <div><strong>Arrêter</strong><p>Décochez la case ou « Arrête l'autopilot ».</p></div>
      </div>
      <div class="tip">Certaines actions (réseau, mail) demandent encore votre accord — c'est voulu pour votre sécurité.</div>
    </div>
  </div>
</div>

<!-- 8 · Mode expert -->
<div class="page page-tuto">
  <div class="eyebrow">Étape 5 · Modules avancés</div>
  <h2>Passer en mode expert</h2>
  <div class="split">
    <div class="shot-frame">
      <img src="{IMG}/04-fenetre-mode-expert.png" alt="Mode expert"/>
      <div class="shot-caption">5 groupes dans la sidebar · retour via « Interface simple »</div>
    </div>
    <div>
      <div class="step-card" style="margin-bottom:0.5rem">
        <div class="sc-num">⚙</div>
        <div><strong>Cliquez « Mode expert »</strong><p>En haut à droite du chat — la sidebar réapparaît.</p></div>
      </div>
      <table>
        <tr><th>Groupe</th><th>Exemples</th></tr>
        <tr><td>💬 Parler &amp; Créer</td><td>Chat, Rêves, 3D, Voix</td></tr>
        <tr><td>📅 Quotidien</td><td>Agenda, Mail, Fichiers, Réseau</td></tr>
        <tr><td>🏠 Environnement</td><td>Maison, Sense, Vision</td></tr>
        <tr><td>🚀 Agent &amp; Ops</td><td>Autopilot, Skills, Deploy</td></tr>
        <tr><td>🔧 Technique</td><td>Terminal, Santé, GitHub</td></tr>
      </table>
      <div class="say-box" style="margin-top:0.5rem">
        <div class="say-label">🧊 Retour au mode simple</div>
        <p>Bouton « Interface simple » en bas de la sidebar — votre choix est mémorisé.</p>
      </div>
    </div>
  </div>
</div>

<!-- 9 · Exemple Wi-Fi -->
<div class="page page-tuto">
  <div class="eyebrow">Exemple pratique</div>
  <h2>Connecter le Wi-Fi (mode expert)</h2>
  <div class="shot-frame" style="margin-bottom:0.65rem">
    <img src="{IMG}/05-mode-expert-reseau.png" alt="Module Réseau" style="max-height:95mm;object-fit:contain"/>
    <div class="shot-caption">Module Réseau → Wi-Fi → Scanner → Connecter</div>
  </div>
  <div class="step-cards" style="flex-direction:row;flex-wrap:wrap">
    <div class="step-card" style="flex:1;min-width:45%"><div class="sc-num">1</div><div><strong>Réseau</strong><p>Groupe Quotidien → 🌐 Réseau</p></div></div>
    <div class="step-card" style="flex:1;min-width:45%"><div class="sc-num">2</div><div><strong>Scanner</strong><p>Onglet Wi-Fi → bouton Scanner</p></div></div>
    <div class="step-card" style="flex:1;min-width:45%"><div class="sc-num">3</div><div><strong>Connecter</strong><p>Sélectionnez un réseau + mot de passe</p></div></div>
    <div class="step-card" style="flex:1;min-width:45%"><div class="sc-num">💬</div><div><strong>Ou en mode simple</strong><p>Dites simplement « Scanne le Wi-Fi » dans le chat</p></div></div>
  </div>
</div>

<!-- 10 · Aide & dépannage -->
<div class="page page-tuto">
  <div class="eyebrow">Besoin d'aide ?</div>
  <h2>Dépannage rapide</h2>
  <div class="help-grid">
    <div class="help-item">
      <strong>😕 L'app ne ressemble pas au guide</strong>
      <span>git pull · Reset-UI-Mode-Simple.bat · Lancer-GaiaOpal-Mode-Simple.bat</span>
    </div>
    <div class="help-item">
      <strong>🪟 La fenêtre ne s'ouvre pas</strong>
      <span>Python 3.11 + PyQt6 · relancez le .bat</span>
    </div>
    <div class="help-item">
      <strong>🧠 Réponses limitées</strong>
      <span>Installez Ollama · Lancer-GaiaOpal-Avec-Ollama.bat</span>
    </div>
    <div class="help-item">
      <strong>📷 Caméra absente</strong>
      <span>Fermez les autres apps · changez de caméra dans la liste</span>
    </div>
    <div class="help-item">
      <strong>🔒 Action bloquée</strong>
      <span>Confirmez la boîte de dialogue — Trust=0 protège vos données</span>
    </div>
    <div class="help-item">
      <strong>😌 Trop compliqué</strong>
      <span>Cliquez « Interface simple » ou le lanceur Mode-Simple</span>
    </div>
  </div>
  <h3 style="margin-top:1rem;font-size:0.9rem">Récapitulatif — 10 gestes à retenir</h3>
  <div class="recap-row">
    <div class="recap-cell">1<br>Lancer</div>
    <div class="recap-cell">2<br>Bienvenue</div>
    <div class="recap-cell">3<br>Question</div>
    <div class="recap-cell">4<br>Réflexion</div>
    <div class="recap-cell">5<br>Média</div>
    <div class="recap-cell">6<br>Autonome</div>
    <div class="recap-cell">7<br>Objectif</div>
    <div class="recap-cell">8<br>Expert</div>
    <div class="recap-cell">9<br>Groupes</div>
    <div class="recap-cell">10<br>Retour simple</div>
  </div>
  <div class="page-end">
    <strong>Vous êtes prêt — parlez à Ga-ia 🧊</strong>
    <span>docs/tuto/MODE-NOVICE.md · github.com/Eliian3009/Gaia-Supervisor</span>
  </div>
</div>
"""


def main() -> None:
    css = css_pdf_bundle()
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Gaia-Opal — Guide utilisateur friendly</title>
  <style>{css}</style>
</head>
<body>
{PAGES}
</body>
</html>"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"OK: {OUT} ({len(html)} bytes, 10 pages)")


if __name__ == "__main__":
    main()
