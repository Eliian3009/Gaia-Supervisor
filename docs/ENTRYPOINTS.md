# Entrypoints Gaia (PC local) — état 2026-08-03

## 1. GaiaCurds (NOUVEAU — recommandé)
**Raccourci bureau** : `GaiaCurds.lnk` → `GaiaCurds.bat`
- Lance `supervisor.py` dans le venv `D:\Gaia\.venv` (pythonw, sans console)
- Détecte si :8001 déjà up → ouvre UI direct
- Sinon lance serveur, attend port, ouvre `http://127.0.0.1:8001`
- **Usage** : double-clic bureau, 1-clic

## 2. Gaia-Opal (legacy, maintenu)
**Raccourci bureau** : `Gaia-Opal.lnk` → `Lancer-GaiaOpal.bat`
- Lance `supervisor.py` + ouvre navigateur (identique GaiaCurds mais .bat différent)
- Pour compat ascendante

## 3. PC officiel (Mini-PC tête) — en cours TeamA/TeamB
- `Lancer-GaiaOpal-Avec-Ollama.bat` → `Ensure-Ollama.ps1` → `os.py native`
- `docs/ENTRYPOINTS.md` sera mis à jour par TeamA/TeamB

---

## Règles imports (inchangées)
1. `import bootstrap` en premier (sys.path: repo, core/, modules/)
2. Ne JAMAIS ajouter `kernel/` au PYTHONPATH (ombre kernel/kernel.py)
3. `apps/base.py::_ensure_kernel_package()` retire kernel/ du path
4. Un seul boot kernel: via `os.py native` (pas double boot_os + gaia_opal)

## Interdits
- Lancer `gaia_opal.py` ET `supervisor.py` en parallèle sans besoin
- PYTHONPATH contenant `.../kernel`
- Imports flat `import kernel` depuis un cwd qui ajoute kernel/ au path

---

## Trust=0 — Points de confirmation HMAC (items livrés/en cours)

| Item | Action | Token requis | État |
|---|---|---|---|
| Mail draft | `draft()` | non (jeton après UI Yes) | ✅ Livré 93cc8ad |
| Mail envoi | `confirm_send(draft_id)` | `confirm_token` HMAC | ✅ Livré 93cc8ad |
| Wi-Fi force | `wifi_connect(..., force=True)` | `confirm_token` HMAC | ✅ Livré 93cc8ad |
| Terminal outils mutatifs | `os.*`, `subprocess.*`, écriture fichiers | `confirm_token` HMAC | 🔄 TeamA/TeamB |
| OAuth stockage | `_store_token()` | fail-closed (keyring→DPAPI→AES) | 🔄 TeamA/TeamB |

Module central : `core/confirm_tokens.py` (HMAC single-use, TTL 300s, `_USED` set)

---

*Mis à jour 2026-08-03 — commit 93cc8ad + équipes parallèles en cours*