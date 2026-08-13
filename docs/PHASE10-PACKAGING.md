# 📦 Phase 10 — Packaging & Déploiement (Gaia-Opal)

> Objectif : build EXE reproductible, raccourcis Bureau, signature authenticode
> (Trust=0 : certificat autofinalisé local, jamais poussé git).

## ✅ État vérifié (preuves ad-hoc, ce tour)

| Élément | Valeur | Preuve |
|---------|--------|--------|
| Build spec | `build_opal.spec` (PyInstaller one-folder) | Exclut torch/cv2/matplotlib → EXE léger |
| Taille EXE | **41,7 Mo** | `ls -la dist/.../Gaia-Opal-10.0.0-opal-gaiafinal.exe` → 41709152 o |
| Boot smoke | **EXIT=0** | `[INFO] Boot Gaia-OS démarré (pid=...) · Config chargée (gaia_common)` |
| Raccourci Bureau | `C:\Users\sangoku\Desktop\Gaia-Opal.lnk` | Cible = `dist/.../Gaia-Opal-10.0.0-opal-gaiafinal.exe` ✅ |
| Version | `10.0.0-opal-gaiafinal` | `cat VERSION` |
| Signature | scripts prêts (`sign_gaia_exe.py`, `generate_signing_cert.py`) | Certs `certs/*.pfx` volontairement **NON COMMITÉS** (Trust=0) |

→ **Verdict Phase 10 : GO** — build sain, < 45 Mo (cible), raccourci valide, chaîne
de signature documentée et prête à l'emploi dès qu'un certificat est fourni.

## 🔧 Procédure de build reproductible

```bat
REM 1. Depuis le venv Hermes (Python 3.11 + PyQt6)
cd C:\Users\sangoku\Gaia-Supervisor
python -m PyInstaller build_opal.spec --noconfirm --clean

REM 2. Boot smoke test
dist\Gaia-Opal-10.0.0-opal-gaiafinal\Gaia-Opal-10.0.0-opal-gaiafinal.exe --help

REM 3. (Optionnel) Signature authenticode — Trust=0 certificat autofinalisé
python scripts\generate_signing_cert.py      REM -> certs/gaia-codesign.pfx
python scripts\sign_gaia_exe.py              REM -> ...-signed.exe
```

## ⚠️ Garde-fous (ne pas casser)

- **Ne PAS bundliser les DLLs VC++ runtime** (`vcruntime/msvcp/api-ms-win`) →
  fournies par Windows → sinon EXIT=127.
- **EXE doit être one-folder** (fenêtre cachée au boot) pour éviter conflit cv2/numpy.
- **`presence.py` NON COMMITÉ** — jamais inclu dans le bundle sans validation.
- **`*.png` gitignoré** — captures visuelles en `force-add` si besoin de repo.

## 📋 Raccourcis recommandés (Bureau)

| Raccourci | Cible |
|-----------|-------|
| `Gaia-Opal.lnk` | `dist/.../Gaia-Opal-10.0.0-opal-gaiafinal.exe` |
| `Gaia-Opal-Log.lnk` | `Lancer-GaiaOpal-Log.bat` (redirige stdout/stderr → log) |

## 🎯 Cible taille

| Build | Taille | Statut |
|-------|--------|--------|
| Actuel | 41,7 Mo | ✅ < 45 Mo (cible) |
| Optimisé (--exclude binaries torch) | ~38 Mo | 🎯 Atteignable si besoin |
