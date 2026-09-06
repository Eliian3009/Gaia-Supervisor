# Spécification V2 — Gaia-Opal Standalone PC-Only

**Version :** 2.0.0  
**Date :** 2026-09-06  
**Auteur :** Robartalito (La Bosse)  
**Objectif :** Adapter Gaia-Opal pour fonctionner en mode standalone (PC-Puissance uniquement, sans mini-pc)

---

## 🎯 Objectif principal

Transformer Gaia-Opal v1.0 (qui nécessite 2 nœuds : PC-Puissance + Mini-PC) en une version **standalone** qui fonctionne sur un seul PC (PC-Puissance avec RTX 4070Ti).

**Cas d'usage :**
- Utilisateur solo avec PC-Puissance (RTX 4070Ti, 32 Go RAM)
- Pas de mini-pc disponible (panne, déplacement, budget)
- Mode dégradé mais fonctionnel

---

## 📊 Différences v1.0 vs V2

| Aspect | v1.0 (2 nœuds) | V2 (Standalone) |
|--------|----------------|-----------------|
| **Nœuds** | PC-Puissance + Mini-PC | PC-Puissance uniquement |
| **Modèles** | Qwen3.8-27B (mini-pc) + légers (PC) | Qwen3.8-27B (PC-Puissance) |
| **Ollama** | 2 instances (10.0.0.1 + 10.0.0.2) | 1 instance (localhost) |
| **Réseau** | RJ45 direct obligatoire | Localhost uniquement |
| **Stockage** | 24 Go (models/) | 17.7 Go (Qwen3.8-27B uniquement) |
| **Fonctionnalités** | Toutes | Mode dégradé (pas de mesh) |

---

## 🏗️ Architecture V2

### Composants conservés
- **PyQt6 UI** : 2 modes, 5 skins, 32 panneaux (inchangé)
- **Ollama** : Instance locale sur PC-Puissance
- **Gaia-OS** : Boot natif (inchangé)
- **ToolRegistry** : Appels outils locaux (inchangé)
- **Sécurité TRUST=0** : Inchangée

### Composants modifiés
- **NodeRegistry** : 1 nœud (PC-Puissance) au lieu de 2
- **Offload** : Supprimé (pas de mini-pc pour déléguer)
- **Mesh RJ45** : Désactivé (pas de connexion inter-nœuds)
- **Nedles2** : Clarifier le concept (orchestrateur local ?)

### Composants supprimés
- **leaf_connect.py** : Connexion NATS vers mini-pc
- **gaia_offload.py** : Délégation vers mini-pc
- **test_mesh.py** : Tests mesh (hors scope V2)

---

## 🔧 Plan d'implémentation

### Étape 1 — Configuration Ollama PC-Only
```bash
# Ollama sur PC-Puissance (localhost:11434)
ollama pull qwen3.8-27b-uncensored-q4_k_m.gguf
ollama serve
```

### Étape 2 — Modifier NodeRegistry
```python
# registry/node_registry.py
# Mode standalone : 1 nœud uniquement
def configure_standalone():
    self.add_node("pc-puissance", "127.0.0.1", role="compute",
                  capabilities=NodeCapabilities(ollama=True, vision=True))
```

### Étape 3 — Adapter gaia_opal_run.py
```python
# gaia_opal_run.py
# Détection automatique du mode
if os.environ.get("GAIA_STANDALONE", "0") == "1":
    # Mode standalone : pas de mesh, localhost uniquement
    config["ollama_host"] = "localhost"
    config["node_mode"] = "standalone"
```

### Étape 4 — Tests V2
- Tests unitaires (inchangés)
- Tests d'intégration (adaptés pour 1 nœud)
- Tests de performance (Qwen3.8-27B sur RTX 4070Ti)

---

## 📊 Critères de succès

| Critère | Objectif |
|---------|----------|
| **Fonctionnement** | Gaia-Opal démarre et répond en mode standalone |
| **Performance** | < 5s de réponse pour Qwen3.8-27B |
| **Mémoire** | < 24 Go RAM utilisée |
| **Tests** | > 90% des tests passent |
| **Sécurité** | TRUST=0 respecté |

---

## ⚠️ Risques

| Risque | Impact | Mitigation |
|--------|--------|------------|
| Qwen3.8-27B trop lente sur RTX 4070Ti | Réponses lentes | Quantification Q4_K_M, batch=1 |
| Incompatibilité avec anciens tests | Échecs tests | Adapter les tests V2 |
| Smart App Control bloque scripts | Messagerie agents | Désactiver temporairement |

---

*Document créé le 2026-09-06 — En attente validation Guye*
