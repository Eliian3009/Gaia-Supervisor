<#
 Steam-Link.ps1 - Ouvre les ports Steam Remote Play sur CETTE machine (puissance)
 et teste la joignabilite des ports Steam du Mini-PC (10.0.0.2).
 Compatible PowerShell 5.1. Lancer en ADMINISTRATEUR.
#>
$ErrorActionPreference = 'Continue'
$MiniPC = '10.0.0.2'

Write-Host '=== STEAM LINK (cette machine) ==='

# 1) ouverture firewall ports Steam (entree)
$Ports = @(
    @{N='Steam-27015-UDP'; P=27015; T='UDP'},
    @{N='Steam-27020-UDP'; P=27020; T='UDP'},
    @{N='Steam-27031-UDP'; P=27031; T='UDP'},
    @{N='Steam-27032-UDP'; P=27032; T='UDP'},
    @{N='Steam-27033-UDP'; P=27033; T='UDP'},
    @{N='Steam-27034-UDP'; P=27034; T='UDP'},
    @{N='Steam-27035-UDP'; P=27035; T='UDP'},
    @{N='Steam-27036-UDP'; P=27036; T='UDP'},
    @{N='Steam-27036-TCP'; P=27036; T='TCP'},
    @{N='Steam-27037-TCP'; P=27037; T='TCP'}
)
foreach ($x in $Ports) {
    try {
        Remove-NetFirewallRule -DisplayName $x.N -ErrorAction SilentlyContinue
        New-NetFirewallRule -DisplayName $x.N -Direction Inbound -Action Allow -Protocol $x.T -LocalPort $x.P -ErrorAction Stop | Out-Null
        Write-Host ('  [OK] ' + $x.T + ' ' + $x.P + ' (' + $x.N + ')')
    } catch { Write-Host ('  [Warn] ' + $x.P + ': ' + $_.Exception.Message) }
}

# 2) Steam ecoute-t-il deja sur 27036 ici ?
Write-Host 'Verification ecoute Steam locale (27036)...'
$listening = Get-NetTCPConnection -LocalPort 27036 -State Listen -ErrorAction SilentlyContinue
if ($listening) { Write-Host '  Steam ECOUTE sur 27036 (Remote Play pret ici)' }
else { Write-Host '  Steam NE ecoute pas encore sur 27036 (lance Steam + Remote Play)' }

# 3) ports Steam du Mini-PC joignables ?
Write-Host ("Test ports Steam Mini-PC ($MiniPC)...")
foreach ($p in @(27036,27015,27020,27031,27035)) {
    $ok = $false
    try {
        $tcp = New-Object System.Net.Sockets.TcpClient
        $ar = $tcp.BeginConnect($MiniPC, $p, $null, $null)
        $ok = $ar.AsyncWaitHandle.WaitOne(800)
        $tcp.Close()
    } catch { $ok = $false }
    Write-Host ("  TCP $p : " + $(if ($ok) { 'OUVERT' } else { 'ferme' }))
}

Write-Host '=== FIN STEAM LINK ==='
Write-Host 'Prochaine etape: dans Steam (les 2 PC), meme compte, activer Remote Play.'
Read-Host 'Entree pour fermer'
