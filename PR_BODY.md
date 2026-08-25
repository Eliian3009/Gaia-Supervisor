# PR — audit/general-fixes → main (Gaia-Opal · 1.0_Final)

**Résumé** : Refonte UI « 5 surfaces » (palette Ctrl+K + barre de modes chat/monitor/operate/compose + navigation 2 niveaux NavTwoTier), nettoyage des modules morts, documentation boot/versions, et sécurisation du lancement.

**Statut validation** : ✅ audit statique GO · ✅ pytest 10/10 · ✅ boot GUI offscreen `BOOT_OK 'Gaia-Opal · 1.0_Final'` + EXIT_CLEAN · ✅ py_compile exit 0.

---

## 🎯 Changements principaux

### 1. Refonte UI — surfaces 5 types (`e7d3efb`)
- **Palette de commandes `Ctrl+K`** (`ui/command_palette.py`) : ouvre un module, bascule de surface, exécute une action.
- **Barre de modes `SurfaceModeBar`** (`ui/surface_mode_bar.py`) : `chat` · `monitor` · `operate` · `compose`, sélectionnable à chaud.
- **`NavTwoTier`** (`ui/shell_chrome.py`) : navigation 2 niveaux unique (Ligne1 = 5 hubs, Ligne2 = modules du hub). Remplace `AgentRail` + `ModuleChipBar` (retirés du layout).
- Vues surfaces (`ui/surface_views.py`) + canevas création (`ui/compose_canvas.py`).

### 2. Suppression modules morts (`dc63b5d`)
`gaia_installer`, `inspector_column`, `knowledge_drawer`, `opal_v3_qss` supprimés — **audit : zéro référence restante** (imports, specs, scripts).

### 3. Corrections bugs réels (`80880f8`)
- `QPalette.ColorRole.Chunk` → `Window`/`Highlight` (rôle inexistant en Qt).
- Imports `gaia_chat` → `core.gaia_chat` ; sélecteurs `expert_stage_host` → `surface_stack`.

### 4. Boot & versions (`544a39f`)
- **`BOOT.md`** : chaîne de boot canonique (`Lancer-GaiaOpal.bat` → `_boot.bat` → `gaia_opal_run.py` → `os.py` → `gaia_opal.py`) + segmentation `VERSION=1.0_Final` vs Volumes `V100→V1900`.
- Suppression 4 `.bat` obsolètes (`-Log` auto-OBSOLETE, `-Supervisor` legacy web, `Checklist-V1.0.1/V1.2.0`).
- Raccourci Bureau **`Gaia-Opal (Live).lnk`** → launcher live (l'exe figé 16/08 est archivé).
- README.md / README.en.md mis à jour (FR/EN).

### 5. Robustesse build/deploy
- `build_opal.spec` corrigé (chemins `core/`, bundle bootstrap/root) · `core.defect_log` dans hiddenimports · `modules/__init__.py` (rend `modules` package) · `deploy/build_and_deploy.ps1` (kill+build+copie Bureau+raccourci 1 passe).
- `.gitignore` : `models/` (24 Go) + `__pycache__/`.
- `.cursorrules` : règles projet Cursor Agent (identité ga-ia, Trust=0).

---

## 🧪 Vérification
| Preuve | Résultat |
|---|---|
| Audit statique (réfs cassées + compile) | GO — 0 référence morte, py_compile 14/14 |
| pytest non-régression | **10/10** (`tests/test_audit_superviseur_fixes.py`) |
| Boot kernel | GREEN 8/8 (`smoke_test.py --boot`) |
| Boot GUI offscreen | **`BOOT_OK 'Gaia-Opal · 1.0_Final' version=1.0_Final`** + EXIT_CLEAN |

## ⚠️ Note fusion
`origin/main` a divergé (dev Tauri/Rust + autres branches, 69 commits). Cette PR porte **uniquement les changements UI/documentation** de `audit/general-fixes`. Un merge classique est recommandé ; conflits possibles sur `README.md` / `VERSION_MANIFEST.json` si `main` a été modifié en parallèle — à résoudre au merge.

## 📎 Liens
- Branche : `audit/general-fixes`
- Ouvrir la PR : https://github.com/Eliian3009/Gaia-Supervisor/pull/new/audit/general-fixes
- Boot/versions : `BOOT.md`
