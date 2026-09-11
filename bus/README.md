# gaia_bus — Bus de messages NATS du mesh Gaia

## Rôle

`gaia_bus` est le socle de communication asynchrone entre les modules Gaia
(Supervisor, Opal, Ollama local, agents) répartis sur le mesh 2 PCs.

- Serveur : NATS Server (exemple historique Windows dans ce fichier :
  `C:/Users/sangoku/gaia-stack/bin/nats-server.exe` — **chemin machine, non portable**)
- Client Python : `nats-py` (**commenté** dans `requirements.txt` du dépôt — **non testé** ici)
- URL configurable via `NATS_URL`
  (défaut : `nats://127.0.0.1:4222`).
  Mesh RJ45 : `NATS_URL=nats://10.0.0.1:4222` (serveur sur le PC-Puissance).
  Linux / Omarchy : même variable ; installer `nats-server` via paquets distro, pas le chemin Windows ci-dessus.

## Convention de sujets

```
gaia.<module>.<action>
```

Exemples :

| Sujet                | Sens                                        |
|----------------------|---------------------------------------------|
| `gaia.ping.ping`     | Ping/réponse (test mesh)                    |
| `gaia.opal.chat`     | Requête chat vers le runtime Opal           |
| `gaia.vision.analyze`| Analyse d'image (PC Puissance, RTX 4070 Ti) |
| `gaia.agenda.add`    | Ajout d'un événement agenda                 |

Wildcards : `gaia.*.ping` (action sur tous les modules), `gaia.opal.>`
(toutes les actions d'Opal).

## Mapping ToolRegistry

Chaque outil enregistré dans la `ToolRegistry` de Gaia-Opal est exposé sur le
bus sous `gaia.<module>.<tool_name>`. Le dispatcher du module souscrit à son
propre préfixe `gaia.<module>.*`, exécute l'outil localement et répond en
request/reply avec un JSON `{ok, result}` ou `{ok: false, error}`.

## Topologie mesh

```
PC Puissance  10.0.0.1   (RTX 4070 Ti, Ollama, nats-server principal)
     |  RJ45 direct, ping ~1 ms
mini-PC       10.0.0.2   (Ryzen9, Ollama UP : qwen3.5:4b, gemma4:12b)
```

- Le `nats-server` tourne sur **10.0.0.1** ; les deux PCs s'y connectent :
  `NATS_URL=nats://10.0.0.1:4222`.
- En mode loopback / dev mono-machine : `NATS_URL=nats://127.0.0.1:4222`.
- Les deux nœuds Ollama sont joignables via des sujets `gaia.llm.<node>.<model>`.
- Mini-PC (10.0.0.2) — modèles présents : `gemma4:12b`, `qwen3.5:4b`,
  `huihui_ai/huihui-4:8b`, `qwen2.5:3b`, `nomic-embed-text:latest`
  (tous à jour au 2026-08-24 via `api/pull`).

## Utilisation

```python
from bus.client import GaiaBus

async with GaiaBus() as bus:
    await bus.subscribe("gaia.ping", handler)
    reply = await bus.request("gaia.ping", {"msg": "hello"})
```

Test réel loopback :

```bash
# Linux / Omarchy (si nats-py est installé — ce n'est pas le cas du venv audit)
python bus/test_mesh.py
# exemple historique Windows (chemin machine, non portable) :
# C:/Users/sangoku/gaia-stack/bus-venv/Scripts/python bus/test_mesh.py
```
