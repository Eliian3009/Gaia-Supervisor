# REVIEW-BRIEF-DEEPSEEK.md — Brief de revue/réorganisation pour DeepSeek V4 Flash

**Modèle cible** : `deepseek/deepseek-v4-flash:free` (OpenRouter)
**Rôle** : Correcteur de code + réorganisateur UI (relit, corrige bugs, optimise,
propose réorg). JAMAIS d'apply aveugle : l'agent présente le diff, l'humain valide.
**Appel** : `modules/code_reviewer.py` → `review_code(path)` (mode reflexion, temp 0.2)
ou prompt dédié via `gaia_chat` / `ollama_chat(base=reviewer_base, model=reviewer_model)`.

**Format de sortie attendu** (code_reviewer l'exige) :
```
<<FIXED>>
<code complet corrigé, imports + docstrings + style conservés>
<<END>>
```
Tout texte AVANT `<<FIXED>>` = résumé. Rien après `<<END>>`.

---

## 1. CONTEXTE — État de l'UI (2026-08-01)

### Arborescence `ui/`
```
ui/
  main_window.py        (285l) — fenêtre, ActivityBar groupée, panels, CRT overlay
  activity_bar.py       (122l) — barre verticale groupée (ACCUEIL/VIE/OUTILS/DEV)
  sidebar.py            (69l)  — panneau latéral gauche (liste contenu module)
  preview.py            (23l)  — PreviewPane (colonne droite, à brancher)
  themes.py             (191l) — 4 thèmes, défaut = "Gaia Retro 70" (orange/rouille)
  widgets/
    crt.py              (301l) — MonitorStack (ÉTAT haut + CAMÉRAS/MICROS bas)
    viewer3d.py         (143l) — STLViewer 2.5D (cuir procédural + wireframe)
  panels/
    base.py             (55l)  — BasePanel (classe mère)
    placeholder.py      (25l)  — PlaceholderPanel (à supprimer si inutilisé)
    creator3d.py        (173l) — Générateur 3D (branche modules/gaia_3d)
    agenda.py           (293l) — Agenda
    dashboard.py        (241l) — Dashboard
    camera.py           (193l) — Caméra
    voice.py            (150l) — Voix
    network.py          (152l) — Réseau
    files.py            (81l)  — Fichiers
    terminal.py         (106l) — Terminal
    presence.py         (128l) — Présence
```

### Panneaux RÉELS (branchés dans main_window._create_panels)
Générateur 3D, Chat, Dashboard, Caméra, Voix, Agenda, Présence, Réseau, Fichiers, Terminal.

### Panneaux PLACEHOLDER (restants, ligne 218-220 de main_window)
GitHub, Santé, Rêves (et au-delà de self.modules). À réorganiser : soit brancher
sur leurs modules `modules/*.py` existants, soit supprimer si doublon.

### Doublons / points d'attention
- **Cube vs Générateur 3D** : ancien `ui_cube.CubeHome` remplacé par
  `ui.panels.creator3d.Creator3DPanel`. Vérifier qu'aucun import `ui_cube` traîne.
- **`placeholder.py`** : utilisé pour les modules non branchés. Garder UNE implémentation.
- **`preview.py`** (23l) : PreviewPane quasi vide. À brancher (aperçu STL ou doc RAG).
- **Chemins en dur** : `gaia_3d.py` fait `Path(r"D:\Gaia\models")` — passer par
  `gc.cfg("base")` (NORME : aucun chemin en dur).
- **`gaia_opal.py` L127** : `venv_py = HERE/../..` fallback inutile (D:\Gaia\.venv
  hardcodé juste après) — nettoyer.

---

## 2. TÂCHES CIBLÉES (priorité)

### P0 — Stabilité (prime sur le style)
- [ ] Vérifier qu'aucun panneau ne crash au boot (tous les `try/except` dans
      `_create_panels` doivent être des placeholders, pas des vrais bugs masqués).
- [ ] `viewer3d.py` : `_make_leather` (setPixel) + `_project` (return) — DÉJÀ corrigé
      ce tour, à re-valider en utilisation réelle.
- [ ] `creator3d.py` : `gaia_3d.generate()` réel (cadquery >40s import) — tester un STL.

### P1 — Réorganisation UI (ta demande « organiser le tout »)
- [ ] Brancher les placeholders GitHub/Santé/Rêves sur leurs modules `modules/*.py`
      (si existants) OU les supprimer proprement de `self.modules`.
- [ ] `preview.py` : brancher un aperçu utile (STL du Générateur 3D OU doc RAG).
- [ ] `sidebar.py` : vérifier que `_side_content` est peuplé pour chaque module réel
      (sinon liste vide = placeholder visuel).
- [ ] Cohérence thème : `apply_theme_opal` applique-t-il à TOUS les widgets
      (ActivityBar, Sidebar, panels, CRT) ? Sinon fuite de couleur.

### P2 — Polish / conformité norme
- [ ] `gaia_3d.py` : `D:\Gaia\models` → `gc.cfg("base")/"models"`.
- [ ] `gaia_opal.py` L127 : supprimer fallback `venv_py` inutile.
- [ ] README : mettre à jour (viewer 3D, chat-actions, devices, DeepSeek correcteur).
- [ ] `THEME_NAMES` : inclut "Gaia Retro 70" (déjà fait) + vérifier cycle thème.

---

## 3. INSTRUCTIONS POUR DEEPSEEK

Quand tu lances une revue, utilise CE brief + le fichier ciblé. Exemple de prompt
(passé via `review_code` ou `ollama_chat`) :

> « Relis `ui/main_window.py` (285 lignes). Contexte : UI PyQt6 Gaia-Opal,
> 10 panneaux réels + placeholders GitHub/Santé/Rêves à réorganiser.
> Tâche P1 : brancher les placeholders sur modules existants OU supprimer proprement.
> Règle : NORME Gaia = aucun chemin/IP/port en dur (utiliser gc.cfg).
> Renvoie le fichier ENTIER dans `<<FIXED>>...<<END>>`, imports + docstrings conservés. »

**Règle journal** (log progressif si lot de fichiers) :
`fichier N/total — % — statut` pour éviter échecs silencieux.

---

## 4. RÉFÉRENCE RAPIDE (endpoints)
- `reviewer_base` = `https://openrouter.ai/api/v1` (gaia.json)
- `reviewer_model` = `deepseek/deepseek-v4-flash:free` (gaia.json)
- `openrouter_key` = `sk-or-...` (gaia.json, À REMPLIR)
- Code correcteur : `modules/code_reviewer.py` → `review_code(path)`
