# Gaia Mesh — Architecture Leaf-Node (PC Puissance → Mini-PC)

## Le problème

Le mini-PC (10.0.0.2) ne peut pas héberger un serveur NATS écoutant sur `0.0.0.0:4222` car le **firewall Windows du mini-PC** bloque le port entrant, même après l'ouverture de la règle.

## La solution : Leaf-Node

Plutôt que d'héberger le bus sur le mini-PC, on **retourne la connexion** :

```
PC PUISANCE (10.0.0.1)                    MINI-PC (10.0.0.2)
NATS server :4222  ◄──────── leaf_connect ───  client (python leaf_connect.py)
NATS monitor :8222                        Ollama :11434
bus/*.py                                   C:\gaia-relay\
```

**Pourquoi ça marche :**
- Le NATS du PC Puissance écoute sur `0.0.0.0:4222` (son firewall autorise les connexions entrantes)
- Le mini-PC initie une connexion **sortante** vers `10.0.0.1:4222` (les connexions sortantes ne sont pas bloquées par le firewall)
- Les messages publiés par le PC Puissance sur `gaia.ping` ou `gaia.vision.request` sont routés vers le leaf

## Ce qu'il faut sur le mini-PC

1. **`C:\gaia-relay\`** (déjà extrait par l'EXE précédent)
2. **`leaf_connect.py`** (ce script) — à placer dans le même dossier que `bus/client.py`
3. **`bus/client.py`** (depuis le PC Puissance)

## Lancer le leaf sur le mini-PC

```powershell
# 1. Aller dans le dossier
cd C:\gaia-relay

# 2. Lancer le leaf (nécessite Python installé)
python leaf_connect.py

# 3. Ou en mode batch (créer start_leaf.bat)
@echo off
cd C:\gaia-relay
python leaf_connect.py
```

## Vérifier depuis le PC Puissance

```bash
# Envoyer un ping au leaf
python -c "
import asyncio, sys
sys.path.insert(0, 'bus')
from client import gaia_bus

async def main():
    async with gaia_bus('nats://localhost:4222') as bus:
        r = await bus.request('gaia.ping', {'test':True}, timeout=10)
        print('REPONSE LEAF:', r)

asyncio.run(main())
"
```

Si le leaf répond `{'pong': True, 'node': 'mini-pc-relais', ...}` → le mesh est **opérationnel**.

## Après : le routeur envoie les requêtes au leaf

Une fois le leaf connecté, le routeur sur le PC Puissance (`router/route.py`) peut publier sur `gaia.vision.request` et le leaf (mini-PC) répondra avec Qwen3-VL-4B. Le PC Puissance peut ainsi déléguer la vision au mini-PC via le mesh.
