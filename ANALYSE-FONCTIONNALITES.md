# Analyse fonctionnalités + reviews (Bugbot / Security)

Date : 2026-08-03  
Branche : `cursor/gaia-os-apps-fonctionnel-4a04`  
Source code dump : `CODE_PROJET_COMPLET` (peut lister des chemins absents de cette branche, ex. `ui/`, `automation/`)  
Preuves runtime : voir `TEST_LOG.md` entrée 2026-08-03

---

## 1. Bugbot — bugs confirmés

### HIGH — Mail : `draft_id` jamais lu après brouillon

- **Fichier** : `apps/mail/panel.py` (`_draft`)
- **Cause** : `email_client.draft` / ToolRegistry renvoient `{"ok": True, "draft_id": "..."}` **au top-level**. Le panneau fait `data = res.get("result") if res.get("ok")` → `None` → `confirm_send` refuse (« Aucun brouillon »).
- **Preuve** (2026-08-03) :
  - API : `draft_id` top-level présent
  - Extraction panneau actuelle : `None` (BUG=True)
  - `call_tool("draft")` : ok + `draft_id` top-level ; panneau lit toujours `None`
- **Fix** : lire `res.get("draft_id")` ou `(res.get("result") or {}).get("draft_id")`.

### HIGH — Wi‑Fi Windows : faux succès après échec netsh

- **Fichier** : `modules/network_devices.py` (`wifi_connect`, ~L517–519)
- **Cause** : sur exception backend Windows, fallback `_sim_wifi_connect(..., force=True)` → `ok` + état SIM « connecté » alors que le Wi‑Fi réel est toujours déconnecté.
- **Fix** : ne pas masquer l’échec Windows en succès SIM ; retourner `gc.err(...)` (ou mode sim **explicite** seulement si `GAIA_NET_BACKEND=sim`).

### MEDIUM — ToolRegistry sans bootstrap = ~119 outils

- Import isolé sans `bootstrap` / scan incomplet → outils Wi‑Fi/BT manquants selon le chemin d’entrée.
- Avec bootstrap + package `kernel` correct : ~136 outils (voir validation 2026-07-30).

### MEDIUM — Kernel boot / services (dump + branche)

- Services référençant `_abstract` / imports `boot/agent_loop` cassés selon dump → boot partiel.
- Chemins hardcodés `D:\Gaia` dans certains modules (portabilité).

---

## 2. Security — findings

### MEDIUM — `force=True` sans preuve de consentement UI

- Backends Wi‑Fi/BT honorent `force` dès qu’il est passé.
- Terminal Opal (`apps/terminal/panel.py`) peut appeler `wifi_connect` / `bt_pair` avec `"force": true` **sans** dialogue d’avertissement Network.
- **Mitigation** : jeton de confirmation court (HMAC / nonce UI) requis quand `force=True` ; Terminal n’accepte pas `force` brut.

### MEDIUM — Terminal + `confirm_send` contourne la confirmation Mail

- Mail exige `QMessageBox` avant `confirm_send`.
- Terminal peut appeler `confirm_send` avec un `draft_id` connu → envoi sans UI Mail.
- **Mitigation** : allowlist Terminal stricte ; `confirm_send` exige un `confirm_token` émis uniquement par le dialogue Mail.

### HIGH (local) — `apps/base.py` fallback `module.function`

- Si le nom contient `.`, `_resolve_fallback` renvoie `(module, func)` arbitraire.
- **Preuve** : `call_tool("os.getcwd")` → `ok: True`, `result: /workspace`.
- Même surface via Terminal → exécution hors ToolRegistry (Trust=0 violé).
- **Fix** : supprimer le branchement `"." in clean` ; allowlist `_FALLBACKS` uniquement ; refuser `os`, `subprocess`, `sys`, etc.

### MEDIUM — OAuth / secrets (dump)

- Fallback plaintext possible pour tokens OAuth selon modules dump.
- Prefer DPAPI / keyring Windows ; jamais écrire secrets en clair dans `data/`.

### LOW — Surface MCP / agent_loop

- Imports / routes dupliquées face/voice FastAPI (dump) → surface d’attaque élargie et comportement ambigu.

---

## 3. Améliorations par domaine (priorisées)

| Domaine | État | P0 / améliorations |
|--------|------|---------------------|
| **Gaia-OS kernel** | Hub + native Opal | Corriger boot services ; ne plus ombrer `kernel` package ; un seul entrypoint UI |
| **Opal apps (14)** | Panneaux OK (smoke) | Mail draft_id ; Terminal allowlist ; états d’erreur homogènes `gc.ok/err` |
| **Wi‑Fi / BT** | SIM PASS | Pas de faux succès Windows→SIM ; tokens `force` ; tests Windows réels sur Mini-PC |
| **Mail** | Brouillon cassé UI | Fix draft_id ; token confirm_send ; pas d’envoi via Terminal |
| **Agenda / Dreams / 3D** | Appelés via tools | Contrats ok/err ; persistance hors éphémère si besoin |
| **Health / presence** | Outils présents | Unifier snapshot ; seuils face documentés |
| **Vision / Voice** | Apps présentes | Dédupliquer routes API ; caméras/mics listés via `devices` |
| **GitHub / Files / RAG** | Outils présents | Secrets env only ; index docs offline-first |
| **Home / Domotic** | Toggle devices | Confirmation humaine pour actions sortantes |
| **Normes Trust=0** | Partiel | Interdire shell / import arbitraire ; force = warning + consent proof |

---

## 4. Correctifs appliqués (2026-08-03) + backlog

**Fait**
1. `apps/base.py` — plus de résolution arbitraire `module.function`.
2. `apps/mail/panel.py` — lit `draft_id` top-level (ou nested `result`).
3. `modules/network_devices.py` — échec Windows → `ok:false` / `wifi_windows_failed` (connect + disconnect).
4. `apps/terminal/panel.py` — refuse noms pointés, `confirm_send`, `force=true`.
5. `tests/test_review_fixes.py` — 3 régressions ; batterie totale **7 passed**.

**Backlog**
- Jetons HMAC / nonce UI pour `force` et `confirm_send` au niveau API (pas seulement UI Terminal).
- ToolRegistry auto-bootstrap + test « 136 outils sans chemin magique ».
- Boot kernel / chemins portables (`D:\Gaia`) / crypto OAuth.

---

## 5. Périmètre non couvert ici

- Mini-PC `10.0.0.x` injoignable depuis le cloud → pas de validation netsh réelle.
- Fichiers du dump absents de cette branche : notés mais non re-testés localement.
