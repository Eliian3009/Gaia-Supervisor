---
name: cyber_audit
description: Regles d'analyse de securite : verifier logs, processus, ports, persistances
category: securite
---

# 🛡️ Cyber Audit

Regles d'analyse de securite : verifier logs, processus, ports, persistances

## Regles d'audit cyber
1. Verifie les logs evenements (Security, System) pour les 24 dernieres heures
2. Liste les connexions reseau etablies et les ports en ecoute
3. Identifie les processus anormaux (CPU, memoire, signature suspecte)
4. Verifie les persistances : startup, scheduled tasks, services, WMI
5. Signale tout IoC identifie avec son niveau de criticite
