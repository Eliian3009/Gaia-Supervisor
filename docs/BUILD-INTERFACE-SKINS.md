# Terminer l'interface et les skins de ga-ia

> Prompt de build à exécuter dans Cursor (mode Agent / Command).
> ga-ia = surcouche logicielle autonome PyQt6 + Ollama (repo `Eliian3009/Gaia-Supervisor`).

## Contexte (socle existant — à lire AVANT d'écrire)
- `.cursorrules` — identité + conventions
- `CONVENTIONS.md` — NORME COMMUNE v1.0.0-opal
- `DEV.md` — setup, tests, layout
- UI : `ui/theme.py` (tokens `THEME`, `build_qss()`, `apply_theme()`),
  `ui/themes.py` (**9 palettes** : Orange Rouille, Claude Sepia, Gaia Crystal,
  Ga-ia Violet, Gaia Retro 70, Gaia Minimal, Gaia Friendly, Opal Pro, Opal Light),
  `core/ui_skin.py` (**5 concepts** : `chat-first`, `hub-tuiles`, `rail-contextuel`
  [défaut], `onglets-recherche`, `flux-unique`), `ui/skin_selector.py`,
  `ui/skin_concept_button.py`, `ui/amber_glass.py`, `ui/minimal_qss.py`,
  `assets/icons/skin/*.svg`.

## Objectif
Finaliser l'interface et le système de skins (thèmes + concepts). Le socle existe ;
il faut combler les lacunes et uniformiser.

## Étapes
1. **AUDIT (lecture)** — inventorie l'état RÉEL de chaque concept skin et chaque thème.
   Liste les lacunes :
   - concepts non rendus / non branchés dans `SkinSelector`
   - thèmes incomplets (clés manquantes dans `ui/themes.THEMES`, contraste WCAG < AA)
   - widgets qui hardcodent des couleurs au lieu de passer par `THEME` / `get_t()`
   - panneaux UI sans QSS cohérent
   - import de `GaiaChatPanel` (`core/gaia_chat.py`) vs `factory_path` plat `"gaia_chat"`
2. **COMPLÉTER** les 5 concepts skin : layout + rendu QSS distincts, commutables à chaud
   via `core/ui_skin.set_ui_skin()` + `SkinSelector` (slug défaut = `rail-contextuel`).
3. **VALIDER** les 9 thèmes : palette complète, contraste WCAG AA, application correcte
   sur tous les widgets via `ui/theme.apply_theme()`.
4. **UNIFORMISER** : aucun hex en dur dans les panneaux — tout passe par `THEME` /
   `get_t()` / `objectName` + QSS. Respecte `CONVENTIONS.md` §1 (`core/gaia_common`)
   et §9 (UI française, accents corrects).
5. **VÉRIFIER** (obligatoire avant « fini ») :
   - `python -m tests.test_imports`
   - `python -m pytest tests/ -q`
   - Lancement réel de l'UI (`python gaia_opal_run.py`) pour valider visuellement
     skins + thèmes commutés à chaud.
6. Ne committe **AUCUN** secret. Branche : `cursor/<descriptif>-055a`.

## Rapport
Résume les lacunes corrigées, les skins/thèmes finalisés, et le résultat des tests
(PASS/FAIL par check).
