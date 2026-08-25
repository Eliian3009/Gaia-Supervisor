# 🚀 Boot & Versions — Gaia-Opal (Gaia-Supervisor)

> Source unique de vérité pour **démarrer** l'app et **comprendre la numérotation**.
> Dernière mise à jour : 2026-08-25 (refonte UI surfaces 5 types).

---

## 1. Quelle version est « la dernière » ?

Il y a **deux numérotations distinctes** — ne pas les confondre :

| Numérotation | Valeur actuelle | Sens | Où |
|---|---|---|---|
| **`VERSION` (release tag)** | **`1.0_Final`** | Build livrable (EXE/MSI/UI/config). Unique source. | `VERSION`, `VERSION_MANIFEST.json`, `core/gaia_common.py` (`GAIA_VERSION`) |
| **Volumes `V100 → V1900`** | GA = **`V1000`** | Roadmap fonctionnelle (parcours de features, pas un tag). | `docs/V1000-GAIAFINAL-ROADMAP.md`, `docs/V1900-FEUILLEAU.md` |

### Versions historiques (OBSOLÈTES — ne plus les utiliser)
- `3.0.0-opal-final` — validation structure v100→v500 (2026-08-11)
- `10.0.0-opal-gaiafinal` — consolidation docs (2026-08-13), renommé `1.0_Final` le 15/08
- `V1.0.1`, `V1.2.0` — checklists de dev obsolètes (voir §4)

> Le titre de la fenêtre affiche `Gaia-Opal · 1.0_Final` (`gaia_opal.py` → `setWindowTitle(f"Gaia-Opal · {GAIA_VERSION}")`).

---

## 2. Chaîne de boot (canonique)

```
Lancer-GaiaOpal.bat
  └─ scripts/launchers/_boot.bat     (boot UNIQUE)
       └─ scripts/launchers/_common.bat   (env + résolution Python + PYTHONPATH)
            ├─ GAIA_BASE résolu (env > config/gaia.json["base"] > racine)
            ├─ PYTHONPATH = racine;core;modules;kernel;tests
            └─ PY = <GAIA_BASE>/.venv/Scripts/python[w].exe
       └─ gaia_opal_run.py            (lanceur robuste : re-exec venv, HiDPI, logs, bannière)
            └─ os.py                   (bannière "Gaia-OS Ready", boot noyau)
                 └─ gaia_opal.py       (UI PyQt6 : GaiaOpalWindow)
```

**Lancer-GaiaOpal.bat est le seul point d'entrée à utiliser.** Les variantes
`Lancer-GaiaOpal-Mode-Expert.bat` / `Lancer-GaiaOpal-Mode-Simple.bat` appellent
le même `_boot.bat` (le mode est géré en interne par l'UI, pas par le .bat).

### Raccourci Bureau
- ✅ **`Gaia-Opal (Live).lnk`** → `C:\Users\sangoku\Gaia-Supervisor\Lancer-GaiaOpal.bat`
  (le launcher **live** du dépôt — toujours à jour)
- ⚠️ `Gaia-Opal-1.0_Final.lnk` (ancien, supprimé le 2026-08-25) pointait vers un
  **EXE figé** du 16/08 (`Desktop/Gaia-Opal-1.0_Final/Gaia-Opal-1.0_Final.exe`) —
  ce n'était PAS le code live. L'exe figé est archivé dans
  `Desktop/_archives_exe_figes/`.

---

## 3. Matrice des lanceurs utiles

| Raccourci | Cible | Usage |
|---|---|---|
| `Lancer-GaiaOpal.bat` | `_boot.bat` | **Boot normal** (recommandé) |
| `Lancer-GaiaOpal-Avec-Ollama.bat` | `gaia_real_env.bat` + Ensure-Ollama.ps1 + `_boot.bat` | PC local avec Ollama :11434 |
| `Lancer-GaiaOpal-Diag.bat` | `_common.bat` + `gaia_opal_run.py` (console + crash log) | Diagnostic (console visible, lit `logs/gaia_crash.log`) |
| `Lancer-Tests-GUI.bat` | `pytest tests/gui/...` (offscreen, GAIA_SIM=1) | Tests GUI smoke |
| `Lancer-Benchmark.bat` | `scripts/launchers/dev/benchmark-*.bat` | Bench modèles / dev |
| `Lancer-Gate-Publication.bat` | `scripts/launchers/dev/gate-publication.bat` | Gate pytest publication |

---

## 4. Nettoyage des doublons/obsolètes (2026-08-25)

Supprimés (redondants ou versions périmées) :
- `Lancer-GaiaOpal-Log.bat` — auto-déclaré **OBSOLETE** (logs désormais dans `logs/` via `gaia_opal_run.py`)
- `Lancer-Supervisor.bat` — pointe vers `supervisor-legacy.bat` (API web legacy :8001, préférer `Lancer-GaiaOpal.bat`)
- `Lancer-Checklist-V1.0.1.bat` — checklist **obsolète** (voir `gate-publication.bat`)
- `Lancer-Checklist-V1.2.0.bat` — checklist **obsolète** (voir `gate-publication.bat`)

---

## 5. ⚠️ Attention : clones/dossiers en double

Il existe **deux arborescences** sur cette machine — ne pas les confondre :

| Chemin | Branche | Rôle |
|---|---|---|
| `C:\Users\sangoku\Gaia-Supervisor` | `audit/general-fixes` (→ main) | **Dépôt canonique** UI PyQt (travail courant) |
| `C:\Users\sangoku\Desktop\Gaia-Supervisor` | `cursor/tauri-rust-chat-f932` | Clone utilisé par Cursor pour le **dev Tauri/Rust** |

Le clone Bureau est sur une branche différente (code Rust/desktop) et ne doit pas être
modifié manuellement. Le raccourci « Live » pointe sur le dépôt canonique ci-dessus.

---

## 6. Vérification rapide (headless)

```bat
set QT_QPA_PLATFORM=offscreen
rem PYTHONPATH machine (posé par _common.bat) requis pour 'import bootstrap'
.\.venv\Scripts\python.exe -c "import gaia_opal; print('BOOT_OK', gaia_opal.GAIA_VERSION)"
```

Ou via le venv runtime : `\D\Gaia\.venv\Scripts\python.exe -m pytest tests/test_audit_superviseur_fixes.py -q`
