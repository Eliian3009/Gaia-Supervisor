# VOLET IV — UI/UX GAIA-OPAL (Volumes 31–40)

> Roadmap développement Gaia-Supervisor — palier 4/10
> Objectif : interface PyQt6 professionnelle, cohérente, anti-slop, sans crash.

---

## Volume 31 — Architecture UI (gaia_opal.py)
**Objectif :** base UI propre et évolutive.

**Actions :**
- Refactor `gaia_opal.py` en classes : `GaiaApp`, `SidebarPanel`, `StackPanel`, `PreviewPanel`
- Séparation logique métier (core) / présentation (ui)
- Re-exec venv via `gaia_opal_run.py` (Python système sans PyQt6 → UI invisible)
- Startup : vérifier venv + PyQt6 avant de lancer l'UI

**Fichiers :** `gaia_opal.py`, `gaia_opal_run.py`, `gaia_opal_panels.py`
**Test :** `python gaia_opal_run.py` depuis le bureau → UI visible en < 10 s
**Critère :** 0 crash au lancement, fenêtre « Gaia-Opal » présente

---

## Volume 32 — Thème cohérent (anti-slop)
**Objectif :** look professionnel type Cursor (brun/grain, pas de dégradés criards).

**Actions :**
- Palette QSS centralisée : couleurs, espacements, typographie (une seule source)
- Grain/brun : cohérent sur PyQt6 + web (voir skill gaia-ui-theme)
- Supprimer les dégradés bleus génériques, padding incohérents
- Dark + light, bascule sans restart

**Fichiers :** `ui/theme.qss`, `gaia_opal.py`
**Test :** capture avant/après sur 5 écrans → cohérence visuelle
**Critère :** 1 fichier de thème, 0 style inline dispersé

---

## Volume 33 — Panneaux dynamiques
**Objectif :** layout réactif et modulaire.

**Actions :**
- Sidebar (navigation) + stack (contenu) + preview (aperçu)
- Ajout/suppression de panneaux à chaud (module 3D, Unreal, Agenda…)
- Drag & drop des panneaux, sauvegarde de layout
- Lazy-load : panneau chargé seulement à l'ouverture

**Fichiers :** `gaia_opal_panels.py`, `ui/`
**Test :** ouvrir/fermer 10 panneaux → mémoire stable
**Critère :** switch de panneau < 100 ms

---

## Volume 34 — Modes Expert / Simple
**Objectif :** deux niveaux d'usage.

**Actions :**
- Mode simple : chat + modules essentiels, tout pré-configuré
- Mode expert : tous les outils, logs, config, console
- Bascule sans relancer (recharge les panneaux)
- .bat : ne PAS forcer GAIA_BASE (sinon re-exec venv saute)

**Fichiers :** `Lancer-GaiaOpal-Mode-Simple.bat`, `Lancer-GaiaOpal-Mode-Expert.bat`, `Reset-UI-Mode-Simple.bat`
**Test :** bascule simple↔expert → panneaux corrects
**Critère :** bascule < 1 s, 0 crash

---

## Volume 35 — Onglet 🧊 3D
**Objectif :** génération STL depuis l'UI.

**Actions :**
- `Panel3D` : prompt + bouton « ✨ Générer STL » + liste des modèles
- Connecter `/api/3d/generate` et `/api/3d/list`
- Aperçu du modèle (rendu trimesh → image)
- Gestion des erreurs (daemon CAD timeout)

**Fichiers :** `gaia_app.py` (tabs.addTab), `modules/gaia_3d.py`
**Test :** générer un cube → STL visible dans la liste + aperçu
**Critère :** génération < 30 s (daemon chaud), aperçu OK

---

## Volume 36 — Onglet Unreal × Hermes
**Objectif :** piloter Unreal depuis Gaia.

**Actions :**
- Section « Unreal Engine × Hermes » : statut, générer C++, compiler, PIE
- Appels : `unreal_generate_cpp`, `unreal_remote_call`, `unreal_build`
- Afficher état : éditeur ouvert ?, build OK ?, port Remote Control
- Workflow Trust=0 : génération → revue → validation → écriture

**Fichiers :** `gaia_app.py`, `core/unreal_client.py`, `config/gaia.json`
**Test :** « statut unreal » → état complet affiché
**Critère :** commandes Unreal exécutables depuis l'UI

---

## Volume 37 — Accessibilité & raccourcis
**Objectif :** usage clavier complet.

**Actions :**
- Raccourcis : Ctrl+T (onglets), Ctrl+F (recherche), Ctrl+Entrée (envoi chat)
- Focus visible, contraste AA sur le thème
- Taille de police réglable
- Tooltips sur tous les boutons

**Fichiers :** `gaia_opal.py`, `ui/theme.qss`
**Test :** checklist 20 raccourcis → tous fonctionnels
**Critère :** 100 % des actions clavier accessibles

---

## Volume 38 — Responsive / HiDPI
**Objectif :** rendu net sur tous les écrans.

**Actions :**
- DPI awareness : `SetProcessDpiAwareness` au démarrage
- Layouts fluides (splitters proportionnels, pas de tailles fixes)
- Test sur 1080p / 1440p / échelle 125–150 %
- Polices vectorielles, icônes SVG

**Fichiers :** `gaia_opal_run.py`, `ui/`
**Test :** capture à 100 % / 125 % / 150 % → pas de flou ni débordement
**Critère :** rendu net partout, layout intact

---

## Volume 39 — Anti-crash UI
**Objectif :** aucune exception ne tue l'interface.

**Actions :**
- Hook global d'exceptions → dialog + log, l'UI continue
- Threads UI : tout callback vers la UI via signals Qt (pas de touches directes)
- Timeout sur les appels réseau/LLM depuis l'UI
- Redémarrage à chaud du module défaillant

**Fichiers :** `gaia_opal.py`, `core/exceptions.py`
**Test :** simuler 10 erreurs (réseau, LLM, fichier) → 0 crash UI
**Critère :** 100 % des erreurs capturées, UI vivante

---

## Volume 40 — Tests GUI
**Objectif :** vérification automatisée de l'UI.

**Actions :**
- `Lancer-Tests-GUI.bat` : suite de smoke tests (ouverture, panneaux, bascule)
- Screenshots automatiques à chaque étape (preuve visuelle)
- Test de régression du thème (palette attendue)
- Journal des tests horodaté

**Fichiers :** `Lancer-Tests-GUI.bat`, `tests/gui/`, `verify_opal.py`
**Test :** lancer la suite → exit 0 + screenshots
**Critère :** suite verte < 3 min, 0 régression visuelle

---

**Validation palier IV :** UI stable 48 h, thème cohérent, 0 crash, tests GUI verts.
