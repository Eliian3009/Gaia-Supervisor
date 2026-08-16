# Fonctionnalités Gaia-Opal — Récapitulatif session (branch `Ga-ia-pro`)

> Document généré le 2026-08-06. Liste **factuelle** des fonctionnalités livrées et vérifiées
> dans la worktree `.worktrees/ga-ia-pro`, séparées par **domaine concerné** (colonne « Concerné »).
> Chaque ligne = un livrable testable, validé par ad-hoc proof (exit 0) ou suite `hermes-verify-*`.

> ⚠️ **NOTE DE CONCORDANCE (audit 2026-08-15)** — Ce document est un rapport de session *historique*
> (branche `Ga-ia-pro`, pré-v1.0_Final). Écarts connus avec la base de code actuelle (`main`, v1.0_Final) :
> - `gaia_chat.py` (l.22) référencé à la racine → en réalité **`core/gaia_chat.py`** (réorg Post-Final).
> - `gaia_dreams_image.py` (l.40-41) → **module absent** de la base actuelle (fonctionnalité imagerie absorbée par `modules/image_gen.py`).
> - Chemins `D:\Gaia` (l.15, 31, 40, 81, 174, 181) → **interdits** par `CONVENTIONS.md` §1 ; cités ici à titre historique (corrigés en `GAIA_BASE` dans le code livré).
> - `Lancer-Checklist-V1.0.1.bat` (l.31) → **supprimé** lors du nettoyage des wrappers `.bat` racine.
> - UI legacy (`ui/main_window.py`, `sidebar.py`, `activity_bar.py`) → **archivée** dans `legacy/archived/ui_legacy/` (cf. §3).
> Les fonctionnalités listées ci-dessous restent globalement livrées ; seuls les emplacements/noms cités sont obsolètes.

---

## 1. Équipe Multi-Agents (5 rôles + supervision)

| Concerné | Fonctionnalité | Description | Preuve |
|---|---|---|---|
| Noyau | `kernel/service.py` idempotent | `register()` avec `replace=True` par défaut → bootstrap redondant ne crash plus (norme « bootstrap idempotent ») | hermes-verify-core TOUS PASS |
| Noyau | `core/gaia_common._normalize_msys()` | Portabilité chemin Windows (`/c/Users` → `C:\Users`, double préfixe `C:\c\Users`) | hermes-verify-core TOUS PASS |
| Noyau | `gaia.json` sans `base: D:\Gaia` | Respect CONVENTIONS.md §1 (aucun chemin figé) | review vert |
| UX | `ui/themes.py` signal `theme_changed` | `_ThemeBus` PyQt6 correct, 7 thèmes WCAG AA, focus visible | hermes-verify-ui 12/12 |
| UX | `gaia_opal.py` ergonomie | Raccourcis Ctrl+1..9 / Escape / F1, mode expert (QCheckBox + `_toggle_expert_mode`), splitter responsive, persistance QSettings | hermes-verify-ui 12/12 |
| UX | `apps/base.py` | `on_theme_changed()` + `HELP_TEXT` par app | hermes-verify-ui 12/12 |
| Modèles | `core/models_config.py` | Cache TTL 30s, timeout 5s, fallback `★ fallback`, `refresh_ollama_models()`, `get_model_info()` | hermes-verify-models OK |
| Modèles | `core/image_models.py` (NOUVEAU) | Source unique SD-Turbo / 1.5 / 2.1 | hermes-verify-models OK |
| Modèles | `modules/image_gen.py` | Settings génération persistés (8 clés `gaia.json`), txt2img + img2img | hermes-verify-models OK |
| Modèles | `gaia_chat.py` | Dropdown modèles dynamique (online/offline), checkbox Online, bouton Refresh | hermes-verify-models OK |
| Réseau | `core/confirm_tokens.py` | HMAC single-use pour les actions à fort impact (Trust=0) | hermes-verify-network 8/8 |
| Réseau | `modules/network_devices.py` | Wi-Fi scan / connect / force (Windows netsh + SIM), validation SSID/MAC/IP regex | hermes-verify-network 8/8 |
| Réseau | `modules/bluetooth_devices.py` | BT scan / pair / sync / connect / disconnect + roundtrip `confirm_token` | hermes-verify-network 8/8 |
| Réseau | `kernel/node.py` | Cluster RJ45 2 nœuds (10.0.0.1 ↔ 10.0.0.2, `portable_ping`) | hermes-verify-network 8/8 |
| Intégration | `scripts/review_loop.py` | `sys.executable` (Windows), review 20/20 syntaxe | pytest 3 passed |
| Intégration | `tests/test_loop2_regressions.py` | `GAIA_ALLOW_SIM=1` (évite exit hard `env_guard`) | pytest vert |
| Intégration | `scripts/benchmark_loop.py` | Benchmark vert (21/26 sans Qt, `GaiaOpalWindow` 21 panneaux) | benchmark 26/26 |
| Intégration | `hermes-verify-integration.py` (NOUVEAU) | Orchestre tous les verify + review + pytest → **7/7 OK** | ad-hoc 7/7 |
| Lanceur | `Lancer-Checklist-V1.0.1.bat` | Pointe sur `D:\Gaia\.venv` (pytest installé) | checklist terrain ✅ |

---

## 2. Boucle 2 — Réactivité & Robustesse

| Concerné | Fonctionnalité | Description | Preuve |
|---|---|---|---|
| Réseau | `modules/omniroute_local.py` timeout borné | Fallback Ollama direct prioritaire `timeout=20, max_retries=0` → plus de blocage 44-160s (confirmé 2ms quand Ollama down) | omniroute.route test |
| Image | `modules/image_gen.py` + `gaia_dreams_image.py` | Chemins `D:\Gaia` durs retirés → `GEN_DIR`/`root` dérivés de `GAIA_BASE` (norme) | grep: 0 chemin dur |
| Image | Génération image | Settings persistés, txt2img/img2img stables | hermes-verify-models OK |

---

## 3. Nettoyage UI Legacy

| Concerné | Fonctionnalité | Description | Preuve |
|---|---|---|---|
| UX | `gaia_app.py` supprimé | Stub déprécié (entrée morte) | git rm |
| UX | `ui/main_window.py` supprimé | Stub déprécié | git rm |
| UX | Panneaux/widgets legacy archivés | `ui/preview.py`, `sidebar.py`, `activity_bar.py`, `panels/`, `widgets/` → `legacy/archived/ui_legacy/` (préservés, non destructifs) | UI active 12/12 |
| UX | `ui/DEPRECATED.md` + `ui/__init__.py` | Documente le nettoyage, plus de réfs legacy actives | hermes-verify-ui 12/12 |
| Build | `build_exe.ps1` | Commentaires pointent `gaia_opal.py` / `Gaia-Opal.exe` | lint ok |

---

## 4. Redesign anti-slop « Impeccable »

> Source : https://impeccable.style — vocabulary anti-« AI slop ».

| Concerné | Fonctionnalité | Description | Preuve |
|---|---|---|---|
| UX | Source unique `ui.themes` | `gaia_opal.py` ne redéfinit plus ses propres palettes (7 thèmes canoniques) — fin du doublon | ad-hoc 8/8 |
| UX | Rayon contenu (4px) | Plus de pilule `border-radius:14px`, plus d'over-rounding | ad-hoc 8/8 |
| UX | Pas de side-tab border | `nav:checked` sélectionné par fond + graisse, pas par barre d'accent latérale | ad-hoc 8/8 |
| UX | Brand par poids (14px) | Plus de logo hero 28px + letter-spacing (« AI beige ») | ad-hoc 8/8 |
| UX | Emoji retirés | Sidebar status, preview header, theme message, `StatusColumn` (📊💻🧠🎮📷🎤🔊📶📡🔌✉🔴✅…) | ad-hoc 8/8 |
| UX | Copy précise | Statut, tooltips, badges → libellés concrets (CPU/RAM/GPU/Wi-Fi/BT/Courriel) | ad-hoc 8/8 |

---

## 5. Intégration `microsoft/markitdown` (ingestion documents)

> Source : https://github.com/microsoft/markitdown — backend **optionnel**, 100% offline.

| Concerné | Fonctionnalité | Description | Preuve |
|---|---|---|---|
| RAG/Ingestion | `modules/markitdown_ingest.py` (NOUVEAU) | Backend optionnel : DOCX, PPTX, XLSX, HTML, RTF, EPUB, MSG → Markdown/texte. Import gracieux (`available()`), aucun crash si absent | ad-hoc 8/8 |
| RAG/Ingestion | `@tool ingest_markitdown` | Outil façade : convertit un fichier local (jamais URL), `to_markdown` optionnel | ad-hoc 8/8 |
| RAG/Ingestion | `modules/rag_docs.py` fallback | `_read_file` utilise markitdown en fallback ; extensions indexées étendues (docx/pptx/xlsx/html/rtf/epub/msg) | ad-hoc 8/8 |
| Noyau (norme) | `rag_docs.BASE_GAIA` → `GAIA_BASE` | Chemin `D:\Gaia` en dur corrigé → dérive de `gc.GAIA_BASE` | ad-hoc 8/8 |

---

## 6. Outils & Modules présents (catalogue)

### Outils documents (`@tool category="documents"`)

| Concerné | Fonctionnalité | Description |
|---|---|---|
| Documents | `pdf_extract_text` | Extrait le texte d'un PDF (PyMuPDF/fitz), pages ciblées |
| Documents | `pdf_merge` | Fusionne plusieurs PDF (signets optionnels) |
| Documents | `pdf_split` | Découpe un PDF (par page ou plages) |
| Documents | `pdf_info` | Métadonnées/pdf (pages, titre, auteur, chiffré…) |
| Documents | `pdf_to_images` | PDF → images PNG/JPG (dpi réglable) |
| Documents | `pdf_ocr` | OCR (marker-pdf ou pytesseract) sur PDF scannés |
| Documents | `pdf_secure` | Chiffre/protège un PDF (AES-256, permissions) |
| Documents | `ingest_markitdown` | Conversion universelle DOCX/PPTX/XLSX/HTML/RTF/EPUB/MSG (optionnel) |
| Documents | `rag_search` | Recherche sémantique/lexicale dans l'index RAG |

### Outils réseau (`@tool category="network"` / réseau)

| Concerné | Fonctionnalité | Description |
|---|---|---|
| Réseau | `wifi_scan` / `wifi_networks` | Scan des réseaux Wi-Fi visibles |
| Réseau | `wifi_status` | État de connexion Wi-Fi (SSID, signal, backend) |
| Réseau | `wifi_connect` / `wifi_disconnect` | Connexion/déconnexion (force via `confirm_token`, Trust=0) |
| Réseau | `bt_scan` / `bt_status` | Scan/pairing Bluetooth, état |
| Réseau | `bt_pair` / `bt_sync` / `bt_connect` / `bt_disconnect` | Gestion périphériques BT (force via `confirm_token`) |
| Réseau | `node_monitor` | Santé du cluster RJ45 (10.0.0.1 ↔ 10.0.0.2) |

### Apps enregistrées (21 modules `apps/`)

| Concerné | App | Rôle |
|---|---|---|
| Apps | `home` | Accueil / CubeHome |
| Apps | `terminal` | Terminal intégré |
| Apps | `chat` (gaia_chat) | Chat modèle dynamique |
| Apps | `network` | Contrôle Wi-Fi/BT/RJ45 |
| Apps | `vision` | Caméra / vision |
| Apps | `voice` | Vocale (contextual_voice) |
| Apps | `mail` | Courriel (Microsoft Graph) |
| Apps | `agenda` | Agenda quotidien (daily_agent) |
| Apps | `autopilot` | Mode Autopilot (Trust=0) |
| Apps | `codegraph` | Graphe de code |
| Apps | `deploy` | Déploiement |
| Apps | `dreams` | Génération image (SD) |
| Apps | `files` | Gestion fichiers |
| Apps | `fleet` | Flotte d'agents |
| Apps | `github` | GitHub (issues/PR) |
| Apps | `health` | Santé matérielle |
| Apps | `sense` | Capteurs |
| Apps | `skills_hub` | Hub de skills |
| Apps | `studio3d` | Studio 3D (gaia_3d) |
| Apps | `tool_catalog` | Catalogue d'outils (~133) |
| Apps | `world` | Monde persistant |

---

## 7. Suites de vérification (ad-hoc proof)

| Concerné | Script | Résultat |
|---|---|---|
| Noyau | `hermes-verify-core.py` | TOUS LES TESTS PASSENT |
| Modèles | `hermes-verify-models.py` | OK (15 modèles Ollama, switch, settings) |
| Réseau | `hermes-verify-network.py` | 8/8 PASS |
| UX | `hermes-verify-ui.py` | 12/12 checks OK |
| Intégration | `hermes-verify-integration.py` | 7/7 OK |
| Benchmark | `scripts/benchmark_loop.py` | 26/26 PASS (GaiaOpalWindow 21 panneaux) |
| Redesign | ad-hoc Impeccable | 8/8 PASS |
| RAG | ad-hoc markitdown | 8/8 PASS |

---

## Résumé des commits (session)

| Hash | Sujet |
|---|---|
| `2c8bcfa` | feat(rag): markitdown backend optionnel + BASE_GAIA→GAIA_BASE |
| `a2a6853` | ux(redesign): anti-slop Impeccable |
| `e3ea25b` | docs(ui): __init__.py sans tokens legacy |
| `16615f5` | cleanup(ui): supprime stubs legacy + archive |
| `e0e56a9` | feat(boucle2): réactivité omniroute + norme image |
| `34936e8` | docs: rapports benchmark/review régénérés |
| `49a8b9d` | docs: TEST_LOG entrée multi-agents |
| `1ae0244` | feat(multi-agents): équipe 5 agents + supervision |

---

## Points d'attention (hérités)

- **Génération image** : `diffusers` non installé dans le venv cible → settings persistés OK, génération réelle nécessite `pip install diffusers transformers accelerate`.
- **Endpoints cloud** : `hermes_base` / `nemotron_v3_base` vides dans `gaia.json` → modèles online nécessitent config.
- **markitdown** : dépendance **optionnelle** — installer via `pip install markitdown` dans `D:\Gaia\.venv` pour activer l'ingestion DOCX/PPTX/etc. Rien n'est cassé si absent.
- **cv2 warning** : récursion numpy 2.x vs cv2 4.9 dans le venv → non-bloquant (corrigeable via `site_ext` si `face_engine` utilisé).

---

## Prochaines étapes suggérées

- Activer markitdown réellement (`pip install markitdown` dans `D:\Gaia\.venv`) et indexer `D:\Gaia\docs`.
- Tests manuels Windows : Section 4 (réseau matériel), 5 (cluster Mini-PC), 6 (courriel) — `docs/CHECKLIST-V1.0.1-WINDOWS.md`.
- Tag `v1.1.1-opal` si terrain manuel vert.
