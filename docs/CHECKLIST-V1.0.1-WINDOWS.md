# Checklist validation v1.0.1 — Windows

*À exécuter sur le PC Puissance (PyQt6 + Ollama + optionnel Mini-PC RJ45).*

## Démarrage rapide (section 3 automatisée)

```bat
Lancer-Checklist-V1.0.1.bat
```

Enchaîne : `benchmark_loop` → `test_apps_smoke` (21 panneaux) → `review_loop`.

| Résultat attendu | Seuil |
|------------------|-------|
| Benchmark | exit 0 · **24/24** bench_features PASS (0 SKIP) |
| Tests GUI | 3/3 tests pytest PASS |
| Relecture | **20/20** syntaxe · 0 🔴🟠🟡 |

---

## 1. Prérequis

| # | Vérification | Commande / détail | OK |
|---|--------------|-------------------|-----|
| 1.1 | Python 3.11 + venv | `.venv\Scripts\python.exe --version` | ☐ |
| 1.2 | PyQt6 | `pip install PyQt6 pytest` | ☐ |
| 1.3 | Ollama | `curl http://127.0.0.1:11434/api/tags` ou `Lancer-GaiaOpal-Avec-Ollama.bat` | ☐ |
| 1.4 | `GAIA_BASE` | Racine dépôt (auto via `Lancer-*.bat`) ou `C:\Gaia` | ☐ |
| 1.5 | Dépendances | `pip install -r tests/requirements-test.txt` (si présent) | ☐ |

---

## 2. Lancement UI

| # | Action | Résultat attendu | OK |
|---|--------|------------------|-----|
| 2.1 | `Lancer-GaiaOpal.bat` | Fenêtre 3 colonnes, **21 apps** sidebar | ☐ |
| 2.2 | Colonne droite | CPU/RAM/GPU, cluster, Wi‑Fi/BT, USB | ☐ |
| 2.3 | Thèmes | Basculer Claude Sepia / Gaia Crystal / Ga-ia Violet | ☐ |
| 2.4 | Fermeture | Pas de `python.exe` orphelin (Gestionnaire des tâches) | ☐ |

---

## 3. Qualité automatisée

```bat
Lancer-Checklist-V1.0.1.bat
```

Ou manuellement :

```bat
Lancer-Benchmark.bat
Lancer-Tests-GUI.bat
python scripts\review_loop.py
```

| # | Critère | Seuil | OK |
|---|---------|-------|-----|
| 3.1 | `benchmark_loop` | exit 0 | ☐ |
| 3.2 | `bench_features` | **24/24 PASS**, 0 SKIP | ☐ |
| 3.3 | `test_apps_smoke` | 3 tests PASS | ☐ |
| 3.4 | `review_loop` | 20/20 · 0 🔴🟠🟡 | ☐ |

Rapports générés : `BENCHMARK-BOUCLE-latest.md`, `REVIEW-BOUCLE-latest.md`

---

## 4. Module Réseau (matériel)

Ouvrir app **Réseau** → activer **Matériel réel**.

| # | Test | OK |
|---|------|-----|
| 4.1 | Scanner Wi‑Fi → SSID réels | ☐ |
| 4.2 | Scanner BT → appareils réels | ☐ |
| 4.3 | Connecter WPA → demande mot de passe | ☐ |
| 4.4 | **Forcer** → dialogue Trust=0 Gaia | ☐ |
| 4.5 | Toggle SIM ↔ Matériel réel | ☐ |

---

## 5. Cluster Mini-PC (RJ45)

| # | Test | OK |
|---|------|-----|
| 5.1 | `ping 10.0.0.2` depuis Puissance | ☐ |
| 5.2 | Colonne droite : nœud Mini-PC vert | ☐ |
| 5.3 | `config\gaia.json` : `node_pc_ip` / `node_minipc_ip` | ☐ |
| 5.4 | Scripts : `Link-MiniPC.ps1` si besoin | ☐ |

---

## 6. Courriel

| # | Test | OK |
|---|------|-----|
| 6.1 | Brouillon local + envoi Graph/SMTP Trust=0 | ☐ |
| 6.2 | Onglet Boîte : dossiers Inbox/Envoyés/Brouillons/Corbeille | ☐ |
| 6.3 | Marquer lu / non lu | ☐ |
| 6.4 | Badge non-lus (colonne droite) + notif ntfy | ☐ |
| 6.5 | Répondre / transférer / recherche / sync brouillons Graph | ☐ |
| 6.6 | Onglet Microsoft OAuth connecté | ☐ |

---

## 7. Apps clés (smoke manuel)

| App | Action rapide | OK |
|-----|---------------|-----|
| Chat | `scan wifi` ou message simple | ☐ |
| Terminal | `wifi_scan` (sans force) | ☐ |
| Agenda | Ajouter une entrée | ☐ |
| Autopilot | `autopilot on` puis objectif test | ☐ |

---

## 8. Build (optionnel)

| # | Test | OK |
|---|------|-----|
| 8.1 | `pyinstaller build_opal.spec --noconfirm --clean` | ☐ |
| 8.2 | `dist\Gaia-Opal-<version>\Gaia-Opal-<version>.exe` démarre | ☐ |
| 8.3 | `iscc installer\gaia_opal.iss` | ☐ |

---

## Dépannage

| Problème | Piste |
|----------|-------|
| PyQt6 absent | `pip install PyQt6` |
| 5 SKIP benchmark | Normal sans PyQt6 — installer PyQt6 sur Windows |
| Ollama down | `Lancer-GaiaOpal-Avec-Ollama.bat` |
| Réseau en SIM | Pas de Wi‑Fi Windows → normal ; tester sur PC avec Wi‑Fi |
| Port 8001 refusé | Normal — utiliser `Lancer-GaiaOpal.bat`, pas `Lancer-Supervisor.bat` sans besoin |

---

## Clôture v1.1.1

Quand sections **2 + 3 + 4 + Gate B Graph** sont OK :

1. Entrée dans `TEST_LOG.md` (modèle dans `docs/RELEASE-V1.1.1-DRAFT.md`)
2. Tag : `git tag v1.1.1-opal`

*(Gate A seule → tag optionnel `v1.0.1-opal` si validation partielle sans Graph)*

---

**Scripts associés :** `Lancer-GaiaOpal.bat` · `Lancer-Benchmark.bat` · `Lancer-Tests-GUI.bat` · `Lancer-Checklist-V1.0.1.bat`
