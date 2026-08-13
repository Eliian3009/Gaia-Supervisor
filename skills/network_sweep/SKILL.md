---
name: network_sweep
description: Scan reseau, inventaire des hotes, detection de ports ouverts et services exposes
category: securite
---

# 🌐 Network Sweep

Scan reseau, inventaire des hotes, detection de ports ouverts et services exposes

## Regles de scan reseau
1. **Decouverte** : utilise ARP table (Get-NetNeighbor) et ping sweep (Test-Connection) pour lister les hotes actifs
2. **Ports** : teste les ports courants (22, 80, 443, 445, 3389, 5985, 5986) sur chaque hote avec Test-NetConnection
3. **Services** : identifie les services exposes via Get-Service et Get-Process sur les hotes accessibles
4. **Dangerosite** : signale tout port dangereux ouvert (RDP 3389, SMB 445, Telnet 23, MSSQL 1433)
5. **Rapport** : genere un tableau structure avec IP, hostname, ports ouverts, services, criticite
