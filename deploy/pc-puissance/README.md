# 🚀 Déploiement PC-Puissance — Gaia-Opal

**Interface Windows 11 pour Gaia-Opal.**

---

## 🚀 Configuration automatique depuis GitHub

### Option 1 : Une seule commande (PowerShell en admin)

```powershell
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/main/deploy/pc-puissance/setup.ps1" -OutFile "$env:TEMP\setup.ps1"; powershell -ExecutionPolicy Bypass -File "$env:TEMP\setup.ps1"
```

### Option 2 : Cloner puis exécuter

```bash
git clone https://github.com/Eliian3009/Gaia-Supervisor.git
cd Gaia-Supervisor\deploy\pc-puissance
powershell -ExecutionPolicy Bypass -File setup.ps1
```

---

## 📋 Ce que le script `setup.ps1` fait automatiquement

| Étape | Action |
|-------|--------|
| **1. Vérifications** | Vérifie Windows 11, admin, connexion internet |
| **2. Dépendances** | Installe Python, Git, Ollama, etc. |
| **3. Clonage** | Clone le dépôt GitHub dans `C:\Gaia-Supervisor` |
| **4. Configuration** | Crée `config/gaia.pc-puissance.json` |
| **5. Python** | Crée un venv et installe les dépendances |
| **6. Firewall** | Ouvre les ports 8080, 11434 |
| **7. Raccourci** | Crée un raccourci sur le bureau |
| **8. Démarrage** | Démarre Gaia-Opal |

---

## 📁 Structure

```
deploy/pc-puissance/
├── setup.ps1            # ⚡ Script configuration automatique (PowerShell)
├── deploy.sh            # Script alternatif (bash/WSL)
└── README.md            # Ce fichier
```

---

## 🌐 Résultat sur le PC-Puissance

Après exécution du script (**script non joué dans l’audit cloud**) :

| Service | URL | Réalité code |
|---------|-----|----------------|
| **Gaia-Opal** | application **PyQt6** (`gaia_opal_run.py`) | **Pas** `http://10.0.0.1:8080` |
| **rust-core** (si lancé) | `http://10.0.0.1:8080/health` | `gaia-rust-core --role compute` |
| **Ollama** | `http://10.0.0.1:11434` | Processus externe |

Le firewall du `setup.ps1` ouvre 8080 et 11434 — 8080 = rust-core, pas l’UI.

---

## 📋 Commandes utiles

```powershell
# Vérifier rust-core (si le binaire tourne — pas l'UI PyQt6)
curl http://localhost:8080/health

# Vérifier Ollama
curl http://localhost:11434/api/tags

# Redémarrer Gaia-Opal
cd C:\Gaia-Supervisor
.venv\Scripts\python.exe gaia_opal_run.py
```

---

## 🌐 Accès depuis les autres devices

| Depuis | URL |
|--------|-----|
| **Mini-PC** (10.0.0.2) | `curl http://10.0.0.1:8080/health` |
| **Tablette** (10.0.0.10) | `curl http://10.0.0.1:8080/health` |

---

*Configuration générée le 2026-09-07 — Robartalito*
*Dernière mise à jour : 2026-09-07*
