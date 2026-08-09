# VOLET V — SÉCURITÉ & HARDENING (Volumes 41–50)

> Roadmap développement Gaia-Supervisor — palier 5/10
> Objectif : surface d'attaque minimale, Trust=0, audit continu. Base : Phase 1+2 déjà appliquée (31/31 PASS).

---

## Volume 41 — Audit continu
**Objectif :** vérifier l'état de sécurité à chaque évolution.

**Actions :**
- Script `hermes-verify-*.py` ad-hoc pour chaque changement (purgé après usage)
- Checklist réutilisable : ports, services, firewall, registre
- Intégrer au CI : audit automatique après chaque merge
- Rapport : PASS/FAIL + preuve (sortie commande)

**Fichiers :** `scripts/audit/`, `tests/security/`
**Test :** audit complet → exit 0, 0 fail
**Critère :** audit rejouable < 2 min, 0 faux positif

---

## Volume 42 — Restriction réseau (firewall)
**Objectif :** LAN uniquement, rien exposé au public.

**Actions :**
- Règles Ollama : Allow 11434 depuis 10.0.0.0/24 (Domain/Private), Block Public (déjà OK)
- Vérifier qu'aucun service écoute sur 0.0.0.0 non nécessaire
- Ports applicatifs via `gc.cfg("server_port")` — jamais en dur
- Scan local hebdomadaire des ports ouverts (netstat)

**Fichiers :** `scripts/security/`, `config/gaia.json`
**Test :** `netstat -ano` → uniquement les ports attendus
**Critère :** 0 port public, 0 règle en dur

---

## Volume 43 — SMB / RDP / IIS durcis
**Objectif :** protocoles legacy fermés ou chiffrés.

**Actions :**
- SMBv1 désactivé (fait), `RequireSecuritySignature=1`, `EncryptData=1` (fait)
- RDP : `fDenyTSConnections=1` (fait) — vérifier après chaque update Windows
- IIS : W3SVC/WAS stoppés + Disabled (fait)
- Vérification post-redémarrage automatique

**Fichiers :** `scripts/security/harden_smb.ps1`, `verify/`
**Test :** après reboot → état inchangé
**Critère :** 100 % persistant après update Windows

---

## Volume 44 — LLMNR / NetBIOS / mDNS
**Objectif :** éliminer les vecteurs d'empoisonnement.

**Actions :**
- LLMNR : `EnableMulticast=0` (fait) sous Dnscache\Parameters
- NetBIOS over TCP/IP : désactivé sur toutes interfaces (fait)
- mDNS/Bonjour : évaluer la désactivation si inutilisé
- Audit : `nbtstat -n` → aucune session

**Fichiers :** `scripts/security/disable_llmnr.ps1`
**Test :** `nbtstat -n`, `ipconfig /all` → NetBIOS off
**Critère :** 0 réponse LLMNR/NetBIOS sur le réseau

---

## Volume 45 — UAC & privilèges
**Objectif :** élévation maîtrisée, jamais systématique.

**Actions :**
- `EnableLUA=1`, `ConsentPromptBehaviorAdmin=5` (fait)
- `FilterAdministratorToken` : évaluer activation
- Comptes : sangoku admin uniquement (vérifier les membres du groupe)
- Interdire les tâches planifiées en SYSTEM non nécessaires

**Fichiers :** `scripts/security/uac.ps1`
**Test :** test d'élévation → prompt UAC systématique
**Critère :** 0 élévation silencieuse, 0 compte fantôme

---

## Volume 46 — Antivirus & AV tiers
**Objectif :** un seul AV actif, à jour.

**Actions :**
- Norton 360 désinstallé (fait), Defender real-time ON (fait)
- Vérifier `AMRunningMode=Normal` à chaque boot
- Signatures à jour : `Update-MpSignature` programmé
- Scanner périodique : planifier un scan rapide hebdomadaire

**Fichiers :** `scripts/security/defender.ps1`
**Test :** `Get-MpComputerStatus` → tous les flags ON
**Critère :** Defender actif + signatures < 7 jours

---

## Volume 47 — Secrets & OAuth
**Objectif :** aucune clé ni identifiant en clair.

**Actions :**
- OAuth QR (Google/Microsoft) : ids JAMAIS saisis dans Gaia, token chiffré
- Clés API (OpenRouter) lues depuis `D:\Gaia\config\gaia.json` — hors du repo
- `.gitignore` : exclure config/gaia.json avec clés
- Contrôle total : notification + confirmation avant envoi/suppression

**Fichiers :** `config/`, `.gitignore`, `core/secrets.py`
**Test :** `git status` → aucune clé trackée
**Critère :** 0 secret dans git, 0 secret dans les logs

---

## Volume 48 — Sandbox subprocess
**Objectif :** exécution de code (LLM) isolée.

**Actions :**
- `gaia_3d` : daemon subprocess isolé, whitelist imports (cadquery, trimesh)
- Sanitize : rejeter open/exec/os/sys/socket/requests/__import__
- Timeouts stricts + kill du daemon si gelé
- Aucun subprocess avec des privilèges élevés

**Fichiers :** `modules/gaia_3d.py`, `core/sandbox.py`
**Test :** spec malveillante (exec) → rejetée, daemon intact
**Critère :** 0 exécution non autorisée, 0 fuite du sandbox

---

## Volume 49 — Audit logs & traçabilité
**Objectif :** savoir qui a fait quoi, quand.

**Actions :**
- `auditpol` : activer l'audit des échecs de connexion et des changements
- Logs applicatifs horodatés et signés (hash des événements sensibles)
- Rétention : 30 jours minimum, archivage chiffré
- Alertes ntfy sur événements critiques (échec admin, accès refusé)

**Fichiers :** `scripts/security/auditpol.ps1`, `core/logger.py`
**Test :** événement simulé → présent dans le journal
**Critère :** 100 % des actions sensibles tracées, alertes actives

---

## Volume 50 — Pen-test interne
**Objectif :** validation externe du hardening.

**Actions :**
- Scan réseau : `nmap` local (127.0.0.1) → ports ouverts attendus uniquement
- Test de bypass : SMB guest, RDP brute-force (1 essai), LLMNR spoof
- Test de phishing interne : clés API dans logs ? secrets en clair ?
- Rapport : score + corrections restantes

**Fichiers :** `scripts/security/pentest/`
**Test :** exécution complète → rapport JSON
**Critère :** 0 fail critique, score ≥ 90 %

---

**Validation palier V :** audit 31/31 + pen-test interne 0 fail critique.
