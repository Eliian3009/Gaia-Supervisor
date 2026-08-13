# Checklist validation v1.2.0-opal — Windows

*À exécuter sur le PC Puissance (PyQt6 + Ollama + optionnel Mini-PC RJ45).*

> **Gate A (automatisée)** déjà validée en SIM/CI — voir [`RELEASE-V1.2.0-OPAL.md`](RELEASE-V1.2.0-OPAL.md).

## Démarrage rapide (section 3 automatisée)

```bat
Lancer-Checklist-V1.2.0.bat
```

Enchaîne : `phase_correction_runner` → `bench_features` → `test_apps_smoke` → `review_loop`.

| Résultat attendu | Seuil |
|------------------|-------|
| Phase correction | 6 phases · **0 échec** |
| Benchmark | **26/26** bench_features PASS |
| Tests GUI | **3/3** test_apps_smoke PASS |
| Relecture | **20/20** syntaxe · 0 🔴🟠🟡 |

---

## 1. Prérequis

| # | Vérification | Commande / détail | OK |
|---|--------------|-------------------|-----|
| 1.1 | Python 3.11 + venv | `.venv\Scripts\python.exe --version` | ☐ |
| 1.2 | PyQt6 | `pip install PyQt6 pytest` | ☐ |
| 1.3 | Ollama | `curl http://127.0.0.1:11434/api/tags` | ☐ |
| 1.4 | `GAIA_BASE` | Racine dépôt ou `C:\Gaia` | ☐ |

---

## 2. Lancement UI v1.2.0

| # | Action | Résultat attendu | OK |
|---|--------|------------------|-----|
| 2.1 | `Lancer-GaiaOpal-Mode-Simple.bat` | Chat plein écran · combo agent · tiroirs 🧠/📷 | ☐ |
| 2.2 | Toggle 🧠 | Centre d'intelligence (ajout, index, recherche) | ☐ |
| 2.3 | Toggle 📷 | Tiroir caméra/micro en bas | ☐ |
| 2.4 | `Lancer-GaiaOpal-Mode-Expert.bat` | Sidebar 24 apps · inspecteur État/Créations | ☐ |
| 2.5 | Fermeture | Pas de `python.exe` orphelin | ☐ |

---

## 3. Qualité automatisée

```bat
Lancer-Checklist-V1.2.0.bat
```

| # | Critère | Seuil | OK |
|---|---------|-------|-----|
| 3.1 | `phase_correction_runner --all` | 0 échec | ☐ |
| 3.2 | `bench_features` | **26/26** PASS | ☐ |
| 3.3 | `test_apps_smoke` | 3 tests PASS | ☐ |
| 3.4 | `review_loop` | 20/20 | ☐ |

---

## 4. Module Réseau (matériel)

| # | Test | OK |
|---|------|-----|
| 4.1 | Scanner Wi‑Fi → SSID réels | ✅ (10 SSID réels : Mon TBNK, BELL765, zenab212…) |
| 4.2 | Scanner BT → appareils réels | ✅ (4 appareils BT réels) |
| 4.3 | Connecter WPA → demande mot de passe | ☐ (interactif — faire devant UI) |
| 4.4 | **Forcer** → dialogue Trust=0 | ☐ (interactif — faire devant UI) |

---

## 5. Cluster Mini-PC (RJ45)

| # | Test | OK |
|---|------|-----|
| 5.1 | `ping 10.0.0.2` depuis Puissance | ✅ (1 ms, TTL=128 — + Ollama Mini-PC 3 modèles) |
| 5.2 | Inspecteur expert : nœud Mini-PC vert | ✅ (registry `ping(mini-pc)` → alive=True, state=online, method=icmp) |

---

## 6. Courriel Graph M365

| # | Test | OK |
|---|------|-----|
| 6.1 | OAuth Microsoft connecté | ☐ |
| 6.2 | Boîte : dossiers + actualiser | ☐ |
| 6.3 | Envoi / reply / forward Trust=0 | ☐ |

---

## 7. Clôture

1. Noter le résultat dans `TEST_LOG.md`
2. Si tout vert : build MSI optionnel
3. Tag déjà posé : `v1.2.0-opal` (gate A) — gate B documente le terrain réel
