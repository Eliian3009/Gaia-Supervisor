<#
 Configure-Puissance.ps1 - Prepare CETTE machine (puissance) pour que le Mini-PC
 se connecte via le lien RJ45 direct (10.0.0.1).
  - Verrouille l'IP du lien direct (si besoin)
  - Ouvre le firewall de partage de fichiers (entree) + ports Steam
  - Verifie le partage GaiaShare
 Compatible PowerShell 5.1. Lancer en ADMINISTRATEUR.
#>
$ErrorActionPreference = 'Continue'

Write-Host '=== CONFIG PUISSANCE (lien direct mini pc) ==='

# 1) interface lien direct
$if = Get-NetAdapter | Where-Object { $_.Name -eq 'Lien direct mini pc' } | Select-Object -First 1
if (-not $if) {
    $if = Get-NetAdapter | Where-Object { $_.Status -eq 'Up' -and $_.Name -notmatch 'Wi-?Fi|WLAN|vEthernet' } | Select-Object -First 1
}
if (-not $if) { Write-Host 'ECHEC: interface lien direct introuvable'; Read-Host; exit 1 }
Write-Host ('Interface: ' + $if.Name)

# 2) verrouille IP 10.0.0.1/24 si absente
$cur = Get-NetIPAddress -InterfaceIndex $if.InterfaceIndex -AddressFamily IPv4 -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $cur -or $cur.IPAddress -ne '10.0.0.1') {
    try {
        Remove-NetIPAddress -InterfaceIndex $if.InterfaceIndex -AddressFamily IPv4 -Confirm:$false -ErrorAction SilentlyContinue
        New-NetIPAddress -InterfaceIndex $if.InterfaceIndex -IPAddress '10.0.0.1' -PrefixLength 24 -ErrorAction Stop
        Write-Host 'IP verrouillee: 10.0.0.1/24'
    } catch { Write-Host ('Warn IP: ' + $_.Exception.Message) }
} else { Write-Host 'IP deja 10.0.0.1/24 (OK)' }

# 3) firewall partage de fichiers (entree) + ports
try {
    Enable-NetFirewallRule -DisplayGroup 'Partage de fichiers et d''imprimantes' -ErrorAction SilentlyContinue
    Write-Host 'Firewall: groupe Partage de fichiers active'
} catch { Write-Host ('Warn fw groupe: ' + $_.Exception.Message) }

$Ports = @(
    @{N='Gaia-SMB-TCP-445'; P=445; T='TCP'},
    @{N='Gaia-SMB-UDP-137'; P=137; T='UDP'},
    @{N='Gaia-SMB-UDP-138'; P=138; T='UDP'},
    @{N='Gaia-Steam-27036-UDP'; P=27036; T='UDP'},
    @{N='Gaia-Steam-27015-UDP'; P=27015; T='UDP'},
    @{N='Gaia-Steam-27036-TCP'; P=27036; T='TCP'}
)
foreach ($x in $Ports) {
    try {
        Remove-NetFirewallRule -DisplayName $x.N -ErrorAction SilentlyContinue
        New-NetFirewallRule -DisplayName $x.N -Direction Inbound -Action Allow -Protocol $x.T -LocalPort $x.P -ErrorAction Stop | Out-Null
        Write-Host ('  [OK] ' + $x.T + ' ' + $x.P + ' (' + $x.N + ')')
    } catch { Write-Host ('  [Warn] ' + $x.P + ': ' + $_.Exception.Message) }
}

# 4) verif partage
$sh = Get-SmbShare -Name 'GaiaShare' -ErrorAction SilentlyContinue
if ($sh) {
    Write-Host ('Partage GaiaShare present -> ' + $sh.Path)
    Get-SmbShareAccess -Name 'GaiaShare' | ForEach-Object { Write-Host ('  acces: ' + $_.AccountName + ' ' + $_.AccessRight) }
} else {
    Write-Host 'Warn: GaiaShare absent. Relance Make-Share.ps1 en admin.'
}

Write-Host '=== FIN CONFIG PUISSANCE ==='
Read-Host 'Entree pour fermer'
