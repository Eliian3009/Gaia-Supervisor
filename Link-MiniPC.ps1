<#
 .SYNOPSIS  CLe USB auto-lien pour le Mini-PC (tete).
 .DESCRIPTION
   Configure la liaison RJ45 exclusive avec la machine puissance (192.168.2.38) :
     1. IP fixe RJ45 du Mini-PC (192.168.2.50/24)
     2. Ouverture firewall (partage fichiers + ports Steam Remote Play)
     3. Mapping du partage GaiaShare en lecteur reseau
     4. Test de joinuite + acces
   Compatible PowerShell 5.1 (intégré Windows) — aucune dépendance pwsh 7.
   A lancer en ADMINISTRATEUR sur le Mini-PC (brancher la clé USB, lancer startup.bat).
#>
$ErrorActionPreference = 'Continue'

$RemoteHost  = '10.0.0.1'   # machine puissance (Lien direct mini pc, Realtek 2.5GbE)
$RemoteShare = 'GaiaShare'
$LocalIP     = '10.0.0.2'   # Mini-PC (tete), IP fixe RJ45 (meme sous-reseau /24)
$DriveLetter = 'G'

# ports a ouvrir (firewall Mini-PC) : partage SMB + Steam Remote Play
$Ports = @(
    @{Name='Gaia-SMB-TCP-445'; Port=445; Proto='TCP'},
    @{Name='Gaia-SMB-UDP-137'; Port=137; Proto='UDP'},
    @{Name='Gaia-SMB-UDP-138'; Port=138; Proto='UDP'},
    @{Name='Gaia-Steam-RemotePlay-27036'; Port=27036; Proto='UDP'},
    @{Name='Gaia-Steam-27015'; Port=27015; Proto='UDP'},
    @{Name='Gaia-Steam-TCP-27036'; Port=27036; Proto='TCP'}
)

function Open-Port {
    param($RuleName, $Port, $Proto)
    try {
        # supprime si existe deja (idempotent)
        Remove-NetFirewallRule -DisplayName $RuleName -ErrorAction SilentlyContinue
        $p = @{'TCP'='TCP';'UDP'='UDP'}[$Proto]
        if ($Proto -eq 'TCP') {
            New-NetFirewallRule -DisplayName $RuleName -Direction Inbound -Action Allow `
                -Protocol TCP -LocalPort $Port -ErrorAction Stop | Out-Null
        } else {
            New-NetFirewallRule -DisplayName $RuleName -Direction Inbound -Action Allow `
                -Protocol UDP -LocalPort $Port -ErrorAction Stop | Out-Null
        }
        Write-Host ("  [OK] port ouvert: $Proto $Port ($RuleName)")
    } catch {
        Write-Host ("  [Warn] port $Port : " + $_.Exception.Message)
    }
}

Write-Host '=== LIEN AUTO MINI-PC (RJ45) ==='

# 1) interface RJ45 active
$iface = Get-NetAdapter | Where-Object { $_.Status -eq 'Up' -and $_.InterfaceDescription -match 'Ethernet|RJ45|Gigabit' } | Select-Object -First 1
if (-not $iface) {
    $iface = Get-NetAdapter | Where-Object { $_.Status -eq 'Up' -and $_.Name -notmatch 'Wi-?Fi|WLAN' } | Select-Object -First 1
}
if (-not $iface) { Write-Host 'ECHEC: aucune interface RJ45 active'; Read-Host 'Entree'; exit 1 }
Write-Host ('Interface RJ45: ' + $iface.Name)

# 2) IP fixe RJ45
$cur = Get-NetIPAddress -InterfaceIndex $iface.InterfaceIndex -AddressFamily IPv4 -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $cur -or $cur.IPAddress -ne $LocalIP) {
    try {
        Remove-NetIPAddress -InterfaceIndex $iface.InterfaceIndex -AddressFamily IPv4 -Confirm:$false -ErrorAction SilentlyContinue
        Remove-NetRoute -InterfaceIndex $iface.InterfaceIndex -DestinationPrefix '0.0.0.0/0' -Confirm:$false -ErrorAction SilentlyContinue
        New-NetIPAddress -InterfaceIndex $iface.InterfaceIndex -IPAddress $LocalIP -PrefixLength 24 -ErrorAction Stop
        Write-Host ('IP fixe posee: ' + $LocalIP + '/24')
    } catch {
        Write-Host ('Warn IP: ' + $_.Exception.Message)
    }
} else {
    Write-Host ('IP deja correcte: ' + $LocalIP)
}

# 3) ouverture firewall (partage + Steam)
Write-Host 'Ouverture firewall (partage + Steam Remote Play)...'
foreach ($p in $Ports) { Open-Port -RuleName $p.Name -Port $p.Port -Proto $p.Proto }
# groupe standard partage de fichiers
try { Enable-NetFirewallRule -DisplayGroup 'Partage de fichiers et d''imprimantes' -ErrorAction SilentlyContinue } catch {}

# 4) test joinuite
Write-Host ('Test ping ' + $RemoteHost + ' ...')
$ok = $false
for ($i = 0; $i -lt 10; $i++) {
    if (Test-Connection -ComputerName $RemoteHost -Count 1 -Quiet -ErrorAction SilentlyContinue) { $ok = $true; break }
    Start-Sleep -Seconds 2
}
if (-not $ok) {
    Write-Host ('ECHEC: ' + $RemoteHost + ' injoignable. Verifie le cable RJ45 entre les 2 PC.')
    Read-Host 'Entree'; exit 1
}
Write-Host ('OK: ' + $RemoteHost + ' joignable (RJ45)')

# 5) mapping partage
$unc = '\\' + $RemoteHost + '\' + $RemoteShare
try {
    if (Get-SmbMapping -LocalPath ($DriveLetter + ':') -ErrorAction SilentlyContinue) {
        Remove-SmbMapping -LocalPath ($DriveLetter + ':') -Force -ErrorAction SilentlyContinue
    }
    New-SmbMapping -LocalPath ($DriveLetter + ':') -RemotePath $unc -Persistent $true -ErrorAction Stop
    Write-Host ('Partage mappe: ' + $DriveLetter + ': -> ' + $unc)
} catch {
    Write-Host ('Warn map: ' + $_.Exception.Message)
}

# 6) confirmation
if (Test-Path ($DriveLetter + ':')) {
    Write-Host ('SUCCES: lien etabli. Contenu de ' + $DriveLetter + ':')
    Get-ChildItem ($DriveLetter + ':') | Select-Object -First 10 | ForEach-Object { Write-Host ('  ' + $_.Name) }
} else {
    Write-Host ('Warn: lecteur ' + $DriveLetter + ': non accessible (droits/partage cote puissance).')
}

Write-Host '=== FIN LIEN AUTO (base prete pour configs futures) ==='
Write-Host 'Prochaine etape: configurer Steam Remote Play sur cette machine + Mini-PC (meme compte Steam, meme reseau RJ45).'
Read-Host 'Appuie sur Entree pour fermer'
