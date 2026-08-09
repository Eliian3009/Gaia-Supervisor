# Guide Mini-PC — Setup partage SMB `gaia` (M1 Cluster)

> À exécuter **sur le Mini-PC** (10.0.0.2, Ryzen9) en **administrateur PowerShell**.
> Objectif : créer le partage `gaia` (SMB) visible depuis la Puissance (10.0.0.1),
> firewall 445 scoping uniquement 10.0.0.1, SMB1 désactivé.

## 0. Prérequis
- Mini-PC branché en **RJ45 direct** à la Puissance (pas Wi-Fi). IP `10.0.0.2/24`.
- Lancer PowerShell **en admin** (clic droit → Exécuter en tant qu'administrateur).
- Le dossier source existe déjà : `D:\Gaia` (ou adapter `GaiaPath` ci-dessous).

## 1. Script (copier-coller tel quel)

```powershell
# --- setup-minipc-gaia-share.ps1 ---
$GaiaPath = "D:\Gaia"
$ShareName = "gaia"
$AllowedIP = "10.0.0.1"

# 1. Dossier source
if (-not (Test-Path $GaiaPath)) { New-Item -ItemType Directory -Path $GaiaPath -Force | Out-Null }

# 2. Supprimer un éventuel partage existant
Remove-SmbShare -Name $ShareName -Force -ErrorAction SilentlyContinue

# 3. Créer le partage (lecture/écriture pour Tous, restreint par firewall)
New-SmbShare -Name $ShareName -Path $GaiaPath -FullAccess "Tout le monde" -ErrorAction Stop

# 4. Désactiver SMB1 (sécurité)
Set-SmbServerConfiguration -EnableSMB1Protocol $false -Force

# 5. Firewall : ouvrir 445 uniquement depuis 10.0.0.1
$fw = Get-NetFirewallRule -DisplayName "Gaia SMB (445)" -ErrorAction SilentlyContinue
if ($fw) { Remove-NetFirewallRule -DisplayName "Gaia SMB (445)" }
New-NetFirewallRule -DisplayName "Gaia SMB (445)" -Direction Inbound `
  -Protocol TCP -LocalPort 445 -RemoteAddress $AllowedIP -Action Allow

Write-Host "OK: partage '$ShareName' cree sur $GaiaPath, firewall scoping $AllowedIP"
```

## 2. Lancer
```powershell
cd D:\Gaia   # ou là où tu as mis le .ps1
.\setup-minipc-gaia-share.ps1
```

## 3. Vérification depuis la Puissance (10.0.0.1)
Dans un terminal (cmd ou git-bash) sur la Puissance :
```bat
net use z: \\10.0.0.2\gaia
dir z:\
```
→ Si `z:\` liste le contenu de `D:\Gaia` du Mini-PC, le cluster est opérationnel.

## 4. Dépannage
- **Error 67** côté Puissance = SMB encore fermé sur Mini-PC → revérifier étape 1/5 (partage + firewall).
- **Accès refusé** = droits NTFS sur `D:\Gaia` → ajouter le user Puissance en lecture.
- **SMB1 required** = un client ancien ; laisser SMB1 off (insecure).

## 5. Routage Ollama (optionnel, après SMB)
Sur la Puissance, `OLLAMA_HOST=0.0.0.0:11434` est déjà actif. Le Mini-PC peut
utiliser `huihui-4:8b` via `http://10.0.0.1:11434` (remote Ollama).

---
*Script source versionné : `deploy/setup-minipc-gaia-share.ps1` (commit cba46d6).*
