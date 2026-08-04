# Checklist validation v1.0.1 — Windows

*À exécuter sur le PC Puissance (PyQt6 + Ollama + optionnel Mini-PC RJ45).*

## 1. Prérequis

| # | Vérification | OK |
|---|--------------|-----|
| 1.1 | Python 3.11 + venv (`.venv` ou `D:\Gaia\.venv`) | ☐ |
| 1.2 | `pip install PyQt6` | ☐ |
| 1.3 | Ollama actif `http://127.0.0.1:11434` | ☐ |
| 1.4 | `GAIA_BASE` = racine dépôt ou `C:\Gaia` | ☐ |

## 2. Lancement

| # | Action | Résultat attendu | OK |
|---|--------|------------------|-----|
| 2.1 | `Lancer-GaiaOpal.bat` | Fenêtre 3 colonnes, 21 apps sidebar | ☐ |
| 2.2 | Colonne droite | CPU/RAM, cluster, Wi‑Fi/BT visible | ☐ |
| 2.3 | Fermeture propre | Pas de processus python orphelin | ☐ |

## 3. Qualité automatisée

```bat
Lancer-Benchmark.bat
Lancer-Tests-GUI.bat
```

| # | Critère | Seuil | OK |
|---|---------|-------|-----|
| 3.1 | `benchmark_loop` exit code | 0 | ☐ |
| 3.2 | `bench_features` | 24/24 PASS (0 SKIP) | ☐ |
| 3.3 | `test_apps_smoke` | 21 panneaux PASS | ☐ |
| 3.4 | `review_loop` | 17/17 · 0 🔴🟠🟡 | ☐ |

## 4. Module Réseau (matériel)

| # | Test | OK |
|---|------|-----|
| 4.1 | Scanner Wi‑Fi → SSID réels visibles | ☐ |
| 4.2 | Scanner BT → appareils visibles | ☐ |
| 4.3 | Connecter WPA → demande mdp / confirmation | ☐ |
| 4.4 | Forcer → dialogue Trust=0 | ☐ |
| 4.5 | Toggle SIM ↔ Matériel réel | ☐ |

## 5. Cluster Mini-PC (RJ45)

| # | Test | OK |
|---|------|-----|
| 5.1 | Ping `10.0.0.2` depuis Puissance | ☐ |
| 5.2 | Colonne droite : nœud Mini-PC vert | ☐ |
| 5.3 | `gaia.json` : `node_pc_ip` / `node_minipc_ip` | ☐ |

## 6. Courriel

| # | Test | OK |
|---|------|-----|
| 6.1 | Brouillon local sans SMTP | ☐ |
| 6.2 | Config SMTP + test connexion (si compte) | ☐ |
| 6.3 | Envoi avec confirmation Trust=0 | ☐ |

## 7. Build (optionnel)

| # | Test | OK |
|---|------|-----|
| 7.1 | `pyinstaller build_opal.spec` | ☐ |
| 7.2 | `Gaia-Opal.exe` démarre | ☐ |
| 7.3 | `iscc installer\gaia_opal.iss` | ☐ |

---

**Validation v1.0.1** : sections 2 + 3 complètes · noter dans `TEST_LOG.md` · tag `v1.0.1-opal`.
