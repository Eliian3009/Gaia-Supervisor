# setup-minipc-gaia-share.ps1
# ============================================================================
# Cree le partage SMB 'gaia' sur le MINI-PC (10.0.0.2) pour le cluster Gaia RJ45.
# A EXECUTER EN ADMINISTRATEUR SUR LE MINI-PC (pas sur la Puissance).
#
# Effet :
#   - cree D:\Gaia si absent
#   - partage 'gaia' en SMB (SMB2/3)
#   - ouvre le port 445 entrant, RESTREINT a l'IP de la Puissance (10.0.0.1)
#   - active le serveur SMB Windows si besoin
#
# Apres execution, depuis la Puissance : net use z: \\10.0.0.2\gaia
# ============================================================================
param(
    [string]$GaiaPath = "D:\Gaia",
    [string]$ShareName = "gaia",
    [string]$PowerIP   = "10.0.0.1"   # IP de la Puissance (seule autorisee)
)

$ErrorActionPreference = "Stop"
Write-Host "== Configuration partage Gaia sur Mini-PC ==" -ForegroundColor Cyan
Write-Host "  Chemin      : $GaiaPath"
Write-Host "  Partage     : $ShareName"
Write-Host "  IP autorisee: $PowerIP"

# 1) Dossier cible
if (-not (Test-Path $GaiaPath)) {
    New-Item -ItemType Directory -Path $GaiaPath -Force | Out-Null
    Write-Host "  [+] Dossier cree : $GaiaPath"
}

# 2) Serveur SMB Windows actif (Windows Pro l'a par defaut ; securise SMB1 OFF)
Set-SmbServerConfiguration -EnableSMB1Protocol $false -Force -ErrorAction SilentlyContinue
Write-Host "  [+] SMB1 desactive (securite)"

# 3) Supprime un partage homonyme existant puis le recree
Remove-SmbShare -Name $ShareName -Force -ErrorAction SilentlyContinue
New-SmbShare -Name $ShareName -Path $GaiaPath -FullAccess "Everyone" `
    -Description "Gaia cluster share (RJ45 direct)" | Out-Null
Write-Host "  [+] Partage '$ShareName' -> $GaiaPath (FullAccess Everyone)"

# 4) Pare-feu : ouvre 445 entrant, scoping strict sur l'IP Puissance
$rule = "Gaia SMB 445 ($PowerIP)"
Remove-NetFirewallRule -DisplayName $rule -ErrorAction SilentlyContinue
New-NetFirewallRule -DisplayName $rule -Direction Inbound `
    -Protocol TCP -LocalPort 445 -Action Allow `
    -RemoteAddress $PowerIP | Out-Null
Write-Host "  [+] Pare-feu : 445/TCP autorise UNIQUEMENT depuis $PowerIP"

Write-Host "`n== Terminé ==" -ForegroundColor Green
Write-Host "Depuis la Puissance, lance : net use z: \\10.0.0.2\$ShareName"
