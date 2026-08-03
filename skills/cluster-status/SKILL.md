---
name: cluster-status
description: État du cluster RJ45 Gaia (2 nœuds). Utiliser pour status, santé, ping, Ollama, topo pc-puissance 10.0.0.1 et mini-pc 10.0.0.2. Pas de VM.
license: local-offline
compatibility: Gaia-OS; kernel/node.py
metadata:
  author: gaia
  app: health
  tools: nodes_list nodes_healthcheck diagnose
---

# Cluster status

## Topo réelle

- PC Puissance `10.0.0.1` — Ollama / compute
- Mini-PC `10.0.0.2` — tête (caméra / présence)
- Lien : **RJ45 only** (gateway `10.0.0.1`)

## Étapes

1. `nodes_healthcheck` ou app **Santé**.
2. Vérifier `link_policy=rj45_only`.
3. Ollama : `http://10.0.0.1:11434` (ou `ollama_base` config).

## Interdit

- Réintroduire `vm-gaia`.
- Traiter un nœud Wi-Fi comme healthy mesh.
