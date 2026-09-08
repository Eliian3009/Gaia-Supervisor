# 📱 Déploiement Tablette — Gaia-Opal

**Interface tactile pour calendrier, météo, nouvelles.**

---

## 🚀 Configuration automatique depuis GitHub

### Option 1 : Une seule commande (depuis la tablette)

```bash
curl -sSL https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/main/deploy/tablette/setup.sh | bash
```

### Option 2 : Cloner puis exécuter

```bash
git clone https://github.com/Eliian3009/Gaia-Supervisor.git
cd Gaia-Supervisor/deploy/tablette
chmod +x setup.sh
./setup.sh
```

---

## 📋 Ce que le script `setup.sh` fait automatiquement

| Étape | Action |
|-------|--------|
| **1. Vérifications** | Vérifie Arch/Omarchy, sudo, connexion internet |
| **2. Dépendances** | Installe Python, pip, curl, etc. |
| **3. Clonage** | Clone le dépôt GitHub dans `/opt/gaia-supervisor` |
| **4. Configuration** | Crée `config/gaia.tablette.json` |
| **5. Python** | Crée un venv et installe les dépendances |
| **6. Firewall** | Ouvre le port 8080 |
| **7. Service** | Crée le service systemd `gaia-tablette.service` |
| **8. Démarrage** | Démarre Gaia-OS |
| **9. Vérification** | Teste que tout fonctionne |

---

## 📁 Structure

```
deploy/tablette/
├── setup.sh             # ⚡ Script configuration automatique
└── README.md            # Ce fichier
```

---

## 🌐 Résultat sur la tablette

Après exécution du script :

| Service | URL | Statut |
|---------|-----|--------|
| **Gaia-OS** | `http://10.0.0.10:8080` | ✅ En ligne |

---

## 📋 Commandes utiles

```bash
sudo systemctl status gaia-tablette    # Statut Gaia-OS
sudo journalctl -u gaia-tablette -f    # Logs
curl http://localhost:8080/health      # Test Gaia-OS
```

---

## 🌐 Accès depuis les autres devices

| Depuis | URL |
|--------|-----|
| **PC-Puissance** (10.0.0.1) | `curl http://10.0.0.10:8080/health` |
| **Mini-PC** (10.0.0.2) | `curl http://10.0.0.10:8080/health` |

---

*Configuration générée le 2026-09-07 — Robartalito*
*Dernière mise à jour : 2026-09-07*
