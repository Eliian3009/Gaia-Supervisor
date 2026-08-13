#!/usr/bin/env python3
"""Génère docs/presentation/tuto-modes.html — tutoriel friendly complet (PDF)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from apps.registry import EXPERT_NAV_GROUPS, get_app  # noqa: E402
from presentation_theme import css_pdf_bundle  # noqa: E402

OUT = ROOT / "docs" / "presentation" / "tuto-modes.html"
IMG = "../tuto/screenshots"
TUTORIALS_JSON = ROOT / "docs" / "presentation" / "modules_tutorials.json"


def _load_tutorial_meta() -> dict[str, dict]:
    data = json.loads(TUTORIALS_JSON.read_text(encoding="utf-8"))
    return {m["id"]: m for m in data.get("modules", [])}


def _nl_phrase(app_id: str, meta: dict[str, dict]) -> str:
    m = meta.get(app_id, {})
    nl = m.get("nl") or []
    if nl:
        phrase = nl[0]
        if not phrase.startswith("«"):
            phrase = f"« {phrase} »"
        return phrase
    return ""


def _purpose(app_id: str, meta: dict[str, dict]) -> str:
    app = get_app(app_id)
    m = meta.get(app_id, {})
    return (m.get("purpose") or (app.description if app else ""))[:72]


def _mod_matrix_html(meta: dict[str, dict]) -> str:
  cols: list[str] = []
  for group_title, app_ids in EXPERT_NAV_GROUPS:
    tiles: list[str] = []
    for app_id in app_ids:
      app = get_app(app_id)
      if not app:
        continue
      nl = _nl_phrase(app_id, meta)
      nl_html = f'<span class="mt-nl">{nl}</span>' if nl else ""
      tiles.append(
        f"""<div class="mod-tile">
          <div class="mt-top"><span class="mt-icon">{app.icon}</span><span class="mt-name">{app.title}</span></div>
          <div class="mt-desc">{_purpose(app_id, meta)}</div>
          {nl_html}
        </div>"""
      )
    cols.append(
      f"""<div class="mod-col">
        <div class="mod-col-head">{group_title}</div>
        {''.join(tiles)}
      </div>"""
    )
  return f"""
  <div class="mod-banner">
    <div class="mb-icon">🧊</div>
    <div>
      <strong>Mode simple — Ga-ia intégrée</strong>
      <span>Le chat regroupe toutes les capacités. Passez en expert pour ouvrir chaque module individuellement.</span>
    </div>
  </div>
  <div class="mod-matrix">{''.join(cols)}</div>"""


def _group_panel_html(group_title: str, app_ids: list[str], meta: dict[str, dict]) -> str:
  rows: list[str] = []
  for app_id in app_ids:
    app = get_app(app_id)
    if not app:
      continue
    nl = _nl_phrase(app_id, meta)
    nl_cell = f'<div class="tr-nl">{nl}</div>' if nl else '<div></div>'
    rows.append(
      f"""<div class="tool-row">
        <div class="tr-icon">{app.icon}</div>
        <div class="tr-body"><strong>{app.title}</strong><p>{_purpose(app_id, meta)}</p></div>
        {nl_cell}
      </div>"""
    )
  return f"""<div class="group-panel">
    <div class="gp-head">{group_title}</div>
    <div class="gp-body">{''.join(rows)}</div>
  </div>"""


def build_pages(meta: dict[str, dict]) -> str:
  matrix = _mod_matrix_html(meta)
  g1, g2, g3, g4, g5 = EXPERT_NAV_GROUPS
  pair_a = _group_panel_html(g1[0], g1[1], meta) + _group_panel_html(g2[0], g2[1], meta)
  pair_b = _group_panel_html(g3[0], g3[1], meta) + _group_panel_html(g4[0], g4[1], meta)
  pair_c = _group_panel_html(g5[0], g5[1], meta)

  return f"""
<!-- 1 · Couverture -->
<div class="page hero-cover">
  <div class="hero-brand">
    <div class="hero-logo">🧊</div>
    <span>Gaia-Opal · Guide complet</span>
  </div>
  <h1>Bienvenue dans<br>Ga-ia</h1>
  <p class="hero-sub">
    Votre compagnon local en français — 21 modules, 5 domaines, une interface
    simple par défaut. Parlez, créez, gérez votre quotidien et vos outils
    techniques sans code ni jargon.
  </p>
  <div class="stat-band" style="max-width:100%">
    <div class="stat-box"><strong>21</strong><span>Modules</span></div>
    <div class="stat-box"><strong>5</strong><span>Groupes</span></div>
    <div class="stat-box"><strong>2</strong><span>Modes UI</span></div>
    <div class="stat-box"><strong>0</strong><span>Trust défaut</span></div>
  </div>
  <div class="hero-pills">
    <span class="pill accent">🌱 Mode simple par défaut</span>
    <span class="pill">💬 Chat en français</span>
    <span class="pill">📷 Caméra &amp; micro</span>
    <span class="pill">🤖 Autopilot</span>
    <span class="pill">⚙ 21 outils experts</span>
    <span class="pill">🔒 Confirmations sécurisées</span>
  </div>
  <div class="hero-footer">
    <div>v1.2 · Août 2026 · Offline-first</div>
    <div>Lancer-GaiaOpal-Mode-Simple.bat</div>
  </div>
</div>

<!-- 2 · Parcours -->
<div class="page page-tuto">
  <div class="eyebrow">Vue d'ensemble</div>
  <h2>Votre parcours en 5 étapes</h2>
  <p class="lead">Suivez ces étapes dans l'ordre — chaque section de ce guide correspond à une étape concrète dans l'application.</p>
  <div class="journey">
    <div class="journey-item"><div class="ji-num">1</div><span class="ji-icon">🚀</span><strong>Lancer</strong><span>Double-clic .bat</span></div>
    <div class="journey-item"><div class="ji-num">2</div><span class="ji-icon">💬</span><strong>Parler</strong><span>Chat naturel</span></div>
    <div class="journey-item"><div class="ji-num">3</div><span class="ji-icon">📷</span><strong>Média</strong><span>Caméra &amp; micro</span></div>
    <div class="journey-item"><div class="ji-num">4</div><span class="ji-icon">🤖</span><strong>Autonome</strong><span>Autopilot</span></div>
    <div class="journey-item"><div class="ji-num">5</div><span class="ji-icon">⚙</span><strong>Modules</strong><span>21 outils experts</span></div>
  </div>
  <div class="mode-compare">
    <div class="mode-box simple">
      <h3>🧊 Mode simple (défaut)</h3>
      <ul>
        <li>Une page : chat Ga-ia + panneau média</li>
        <li>Pas de sidebar — zéro liste intimidante</li>
        <li>Toutes les capacités via langage naturel</li>
        <li>Suggestions cliquables sous le chat</li>
        <li>Idéal pour débuter et l'usage quotidien</li>
      </ul>
    </div>
    <div class="mode-box expert">
      <h3>⚙ Mode expert</h3>
      <ul>
        <li>Sidebar avec 5 groupes thématiques</li>
        <li>20 modules accessibles individuellement</li>
        <li>Contrôles fins (Wi-Fi, mail, terminal…)</li>
        <li>Colonne statut système visible</li>
        <li>Retour « Interface simple » en 1 clic</li>
      </ul>
    </div>
  </div>
  <div class="tip">💡 <strong>Astuce :</strong> 80 % des besoins se règlent en mode simple. Le mode expert sert aux réglages précis et aux workflows avancés.</div>
</div>

<!-- 3 · Architecture interface -->
<div class="page page-tuto">
  <div class="eyebrow">Anatomie de l'interface</div>
  <h2>3 zones — une expérience claire</h2>
  <p class="lead">En mode simple, l'écran se divise en zones logiques. En mode expert, la sidebar remplace la simplicité par un accès direct aux modules.</p>
  <div class="layout-map">
    <div class="layout-zone chat">
      <div class="lz-head">💬 Zone conversation</div>
      <div class="lz-body">
        <div class="lz-item">🧊 <em>Ga-ia</em> — en-tête + mode autonome</div>
        <div class="lz-item">💙 Bulle <em>Vous</em> — votre message</div>
        <div class="lz-item">💭 Bulle <em>Réflexion</em> — ce que Ga-ia comprend</div>
        <div class="lz-item">💚 Bulle <em>Ga-ia</em> — réponse en français simple</div>
        <div class="lz-item">✨ <em>Suggestions</em> — phrases prêtes à cliquer</div>
        <div class="lz-item">✎ Champ + bouton <em>Envoyer</em></div>
      </div>
    </div>
    <div class="layout-zone media">
      <div class="lz-head">📷 Zone média</div>
      <div class="lz-body">
        <div class="lz-item">📷 Aperçu caméra live</div>
        <div class="lz-item">🎤 Barres niveau micro</div>
        <div class="lz-item">↔ Switch caméra / micro</div>
        <div class="lz-item">🔇 Couper le son</div>
        <div class="lz-item">👁 Masquer le panneau</div>
        <p style="margin-top:0.5rem;font-size:0.65rem">Accessible sans quitter le chat — ou via « Montre ma caméra ».</p>
      </div>
    </div>
    <div class="layout-zone side">
      <div class="lz-head">⚙ Sidebar expert</div>
      <div class="lz-body">
        <div class="lz-item">💬 Parler &amp; Créer</div>
        <div class="lz-item">📅 Quotidien</div>
        <div class="lz-item">🏠 Environnement</div>
        <div class="lz-item">🚀 Agent &amp; Ops</div>
        <div class="lz-item">🔧 Technique</div>
        <div class="lz-item" style="margin-top:0.35rem;border-color:var(--accent)">🧊 Interface simple</div>
        <p style="margin-top:0.45rem;font-size:0.62rem">Visible uniquement en mode expert. Chaque groupe ouvre 4 modules.</p>
      </div>
    </div>
  </div>
  <div class="result"><strong>À retenir :</strong> le mode simple cache la sidebar — Ga-ia route automatiquement vers le bon module quand vous parlez.</div>
</div>

<!-- 4 · Cartographie 21 modules -->
<div class="page page-tuto">
  <div class="eyebrow">Référence · 21 modules</div>
  <h2>Cartographie complète des outils</h2>
  <p class="lead">Vue alignée sur la sidebar mode expert — chaque tuile indique une phrase à dire en mode simple.</p>
  {matrix}
  <div class="tip" style="margin-top:0.55rem">Les actions sensibles (Wi-Fi, mail, deploy) demandent toujours votre confirmation — Trust=0 par défaut.</div>
</div>

<!-- 5 · Lancement -->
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
      <div class="step-card"><div class="sc-num">1</div><div><strong>Ouvrez le dossier</strong><p><code>Documents\\Gaia-Supervisor</code></p></div></div>
      <div class="step-card"><div class="sc-num">2</div><div><strong>Lancez le mode simple</strong><p><code>Lancer-GaiaOpal-Mode-Simple.bat</code></p></div></div>
      <div class="step-card"><div class="sc-num">3</div><div><strong>Lisez l'accueil Ga-ia</strong><p>Message de bienvenue + capacités principales.</p></div></div>
      <div class="step-card"><div class="sc-num">4</div><div><strong>Cliquez une suggestion</strong><p>Ex. « Que peux-tu faire pour moi ? »</p></div></div>
      <div class="say-box"><div class="say-label">✨ Résultat attendu</div><p>Fenêtre sombre avec chat Ga-ia — pas de liste de 21 apps sur le côté.</p></div>
      <div class="launcher-grid">
        <div class="launcher"><strong>Mode expert</strong><br><code>Lancer-GaiaOpal-Mode-Expert.bat</code></div>
        <div class="launcher"><strong>Avec Ollama</strong><br><code>Lancer-GaiaOpal-Avec-Ollama.bat</code></div>
        <div class="launcher"><strong>Reset UI simple</strong><br><code>Reset-UI-Mode-Simple.bat</code></div>
        <div class="launcher"><strong>Mise à jour</strong><br><code>git pull</code> dans le dossier</div>
      </div>
    </div>
  </div>
</div>

<!-- 6 · Conversation -->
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
        <div class="bl bl-agent"><strong>Ga-ia</strong><br>Réponse simple</div>
      </div>
      <div class="step-card" style="margin-bottom:0.4rem"><div class="sc-num">✎</div><div><strong>Tapez en bas</strong><p>« Décrivez ce que vous voulez… » puis Entrée ou Envoyer.</p></div></div>
      <div class="say-box"><div class="say-label">💬 Essayez</div><p>« Crée une image d'un coucher de soleil »<br>« Génère un objet 3D : une tasse »<br>« Montre mon agenda »</p></div>
    </div>
  </div>
</div>

<!-- 7 · Phrases par catégorie -->
<div class="page page-tuto">
  <div class="eyebrow">Référence rapide</div>
  <h2>Ce que vous pouvez dire — par domaine</h2>
  <div class="tools-cat">💬 Parler &amp; Créer</div>
  <div class="chips-friendly">
    <div class="chip-f"><em>« Que peux-tu faire ? »</em> — découvrir les capacités</div>
    <div class="chip-f"><em>« Crée une image de… »</em> — illustration locale</div>
    <div class="chip-f"><em>« Génère un rêve »</em> — cycle onirique Gaia</div>
    <div class="chip-f"><em>« Objet 3D : une lampe »</em> — export STL</div>
  </div>
  <div class="tools-cat">📅 Quotidien</div>
  <div class="chips-friendly">
    <div class="chip-f"><em>« Montre mon agenda »</em> — synthèse du jour</div>
    <div class="chip-f"><em>« Rédige un mail à… »</em> — brouillon courriel</div>
    <div class="chip-f"><em>« Cherche dans mes documents »</em> — RAG fichiers</div>
    <div class="chip-f"><em>« Scanne le Wi-Fi »</em> — réseaux disponibles</div>
  </div>
  <div class="tools-cat">🏠 Environnement &amp; 🚀 Agent</div>
  <div class="chips-friendly">
    <div class="chip-f"><em>« Liste domotique »</em> — appareils maison</div>
    <div class="chip-f"><em>« Brief monde »</em> — actualités WorldMonitor</div>
    <div class="chip-f"><em>« Active l'autopilot »</em> — mode autonome</div>
    <div class="chip-f"><em>« Liste les skills »</em> — compétences agent</div>
  </div>
  <div class="flow" style="margin-top:0.75rem">
    <div class="step"><div class="num">☀</div><p><strong>Matin</strong><br>Lancer + agenda</p></div>
    <div class="step"><div class="num">🎨</div><p><strong>Créer</strong><br>Image ou 3D</p></div>
    <div class="step"><div class="num">🌐</div><p><strong>Connecter</strong><br>Wi-Fi si besoin</p></div>
  </div>
</div>

<!-- 8 · Média -->
<div class="page page-tuto">
  <div class="eyebrow">Étape 3 · Média</div>
  <h2>Caméra &amp; micro intégrés</h2>
  <div class="split">
    <div class="shot-frame">
      <img src="{IMG}/01-fenetre-mode-simple.png" alt="Panneau média"/>
      <div class="shot-caption">Panneau à droite — sans quitter le chat</div>
    </div>
    <div class="step-cards">
      <div class="step-card"><div class="sc-num">📷</div><div><strong>Caméra</strong><p>Bouton ou « Montre ma caméra » — aperçu live.</p></div></div>
      <div class="step-card"><div class="sc-num">🎤</div><div><strong>Micro</strong><p>Barres vertes quand vous parlez — « Active le micro ».</p></div></div>
      <div class="step-card"><div class="sc-num">↔</div><div><strong>Switch</strong><p>Basculez caméra ↔ micro d'un clic.</p></div></div>
      <div class="step-card"><div class="sc-num">👁</div><div><strong>Masquer</strong><p>Le chat prend toute la largeur.</p></div></div>
      <div class="say-box"><div class="say-label">👁 Module Vision (expert)</div><p>Pour détection de présence avancée : groupe Environnement → Vision.</p></div>
    </div>
  </div>
</div>

<!-- 9 · Autopilot -->
<div class="page page-tuto">
  <div class="eyebrow">Étape 4 · Autonomie</div>
  <h2>Mode autonome (Autopilot)</h2>
  <div class="split split-wide">
    <div class="shot-frame">
      <img src="{IMG}/03-mode-simple-autopilot.png" alt="Mode autonome"/>
      <div class="shot-caption">Case « Mode autonome » en haut du chat</div>
    </div>
    <div class="step-cards">
      <div class="step-card"><div class="sc-num">☑</div><div><strong>Activer</strong><p>Case à cocher ou « Active le mode autonome ».</p></div></div>
      <div class="step-card"><div class="sc-num">🎯</div><div><strong>Objectif</strong><p>« Génère une image d'un dragon et enregistre-la »</p></div></div>
      <div class="step-card"><div class="sc-num">🐋</div><div><strong>Fleet</strong><p>Module Fleet — plusieurs agents en parallèle (expert).</p></div></div>
      <div class="step-card"><div class="sc-num">⏹</div><div><strong>Arrêter</strong><p>Décochez ou « Arrête l'autopilot » — Kill d'urgence en expert.</p></div></div>
      <div class="tip">Deploy, fleet et actions réseau demandent confirmation — sécurité Trust=0.</div>
    </div>
  </div>
</div>

<!-- 10 · Modules Parler & Quotidien -->
<div class="page page-tuto">
  <div class="eyebrow">Modules détaillés · 1/3</div>
  <h2>Parler &amp; Créer · Quotidien</h2>
  <p class="lead">8 outils pour converser, créer et gérer votre journée — accessibles en expert ou via le chat.</p>
  <div class="group-pair">{pair_a}</div>
</div>

<!-- 11 · Modules Env & Agent -->
<div class="page page-tuto">
  <div class="eyebrow">Modules détaillés · 2/3</div>
  <h2>Environnement · Agent &amp; Ops</h2>
  <p class="lead">8 outils pour la maison connectée, la veille et l'automatisation avancée.</p>
  <div class="group-pair">{pair_b}</div>
</div>

<!-- 12 · Modules Technique -->
<div class="page page-tuto">
  <div class="eyebrow">Modules détaillés · 3/3</div>
  <h2>Technique · Outils avancés</h2>
  <p class="lead">4 modules pour développeurs et diagnostics — terminal JSON, graphe de code, santé cluster, GitHub.</p>
  <div class="group-pair" style="grid-template-columns:1fr">
    {pair_c}
  </div>
  <div class="tools-cat">🔧 Raccourcis lanceurs Windows</div>
  <div class="launcher-grid">
    <div class="launcher"><code>Lancer-GaiaOpal-Mode-Simple.bat</code> — chat par défaut</div>
    <div class="launcher"><code>Lancer-GaiaOpal-Mode-Expert.bat</code> — sidebar complète</div>
    <div class="launcher"><code>Lancer-GaiaOpal-Avec-Ollama.bat</code> — IA locale</div>
    <div class="launcher"><code>Reset-UI-Mode-Simple.bat</code> — réinitialiser l'UI</div>
  </div>
</div>

<!-- 13 · Mode expert + Wi-Fi -->
<div class="page page-tuto">
  <div class="eyebrow">Étape 5 · Mode expert</div>
  <h2>Passer en expert &amp; exemple Wi-Fi</h2>
  <div class="split">
    <div>
      <div class="shot-frame" style="margin-bottom:0.5rem">
        <img src="{IMG}/04-fenetre-mode-expert.png" alt="Mode expert"/>
        <div class="shot-caption">Sidebar 5 groupes · bouton « Interface simple »</div>
      </div>
      <div class="shot-frame">
        <img src="{IMG}/05-mode-expert-reseau.png" alt="Module Réseau" style="max-height:70mm;object-fit:contain"/>
        <div class="shot-caption">Module Réseau — Wi-Fi → Scanner → Connecter</div>
      </div>
    </div>
    <div class="step-cards">
      <div class="step-card"><div class="sc-num">⚙</div><div><strong>Mode expert</strong><p>Bouton en haut à droite — la sidebar réapparaît.</p></div></div>
      <div class="step-card"><div class="sc-num">🌐</div><div><strong>Wi-Fi</strong><p>Quotidien → Réseau → Scanner → Connecter.</p></div></div>
      <div class="step-card"><div class="sc-num">💬</div><div><strong>En mode simple</strong><p>« Scanne le Wi-Fi » fait la même chose via le chat.</p></div></div>
      <div class="say-box"><div class="say-label">🧊 Retour simple</div><p>« Interface simple » en bas de sidebar — choix mémorisé.</p></div>
      <div class="result"><strong>Expert ≠ compliqué :</strong> même logique, mais chaque outil a son panneau dédié avec boutons explicites.</div>
    </div>
  </div>
</div>

<!-- 14 · Dépannage -->
<div class="page page-tuto">
  <div class="eyebrow">Besoin d'aide ?</div>
  <h2>Dépannage &amp; récapitulatif</h2>
  <div class="help-grid">
    <div class="help-item"><strong>😕 L'app ne ressemble pas au guide</strong><span>git pull · Reset-UI-Mode-Simple.bat · Lancer-GaiaOpal-Mode-Simple.bat</span></div>
    <div class="help-item"><strong>🪟 Fenêtre ne s'ouvre pas</strong><span>Python 3.11 + PyQt6 · relancez le .bat</span></div>
    <div class="help-item"><strong>🧠 Réponses limitées</strong><span>Ollama installé · Lancer-GaiaOpal-Avec-Ollama.bat</span></div>
    <div class="help-item"><strong>📷 Caméra absente</strong><span>Fermez autres apps · changez de caméra dans la liste</span></div>
    <div class="help-item"><strong>🔒 Action bloquée</strong><span>Confirmez la boîte de dialogue — Trust=0 protège vos données</span></div>
    <div class="help-item"><strong>😌 Trop compliqué</strong><span>« Interface simple » ou le lanceur Mode-Simple</span></div>
  </div>
  <h3 style="margin-top:0.85rem;font-size:0.9rem">Récap — 12 gestes essentiels</h3>
  <div class="recap-row cols-6">
    <div class="recap-cell">1<br>Lancer</div>
    <div class="recap-cell">2<br>Parler</div>
    <div class="recap-cell">3<br>Média</div>
    <div class="recap-cell">4<br>Autonome</div>
    <div class="recap-cell">5<br>21 modules</div>
    <div class="recap-cell">6<br>Expert</div>
    <div class="recap-cell">7<br>Wi-Fi</div>
    <div class="recap-cell">8<br>Agenda</div>
    <div class="recap-cell">9<br>Créer</div>
    <div class="recap-cell">10<br>Mail</div>
    <div class="recap-cell">11<br>Trust</div>
    <div class="recap-cell">12<br>Retour</div>
  </div>
  <div class="page-end">
    <strong>Vous maîtrisez Ga-ia — parlez, créez, explorez 🧊</strong>
    <span>docs/tuto/MODE-NOVICE.md · Gaia-Opal-Interfaces-21-modules.pdf · github.com/Eliian3009/Gaia-Supervisor</span>
  </div>
</div>
"""


def main() -> int:
    meta = _load_tutorial_meta()
    pages = build_pages(meta)
    css = css_pdf_bundle()
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Gaia-Opal — Guide utilisateur complet</title>
  <style>{css}</style>
</head>
<body>
{pages}
</body>
</html>"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    page_count = pages.count('class="page')
    print(f"OK: {OUT} ({len(html)} bytes, {page_count} pages)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
