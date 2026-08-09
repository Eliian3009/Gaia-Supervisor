# Volume 44 - Desactivation LLMNR + NetBIOS over TCP/IP (PowerShell 5.1 natif)
#
# Objectif (docs/roadmap/volet-05-securite.md, Volume 44) : eliminer les
# vecteurs d'empoisonnement LLMNR / NetBIOS sur cette machine.
#
# Actions (idempotentes - relancer sans effet de bord) :
#   (a) LLMNR : EnableMulticast=0 sous HKLM\SOFTWARE\Policies\Microsoft\
#       Windows NT\DNSClient (cle de politique, prioritaire sur la cle
#       service DNSCache\Parameters).
#   (b) NetBIOS over TCP/IP : TcpipNetbiosOptions=2 sur CHAQUE interface
#       IP-enabled (Get-WmiObject Win32_NetworkAdapterConfiguration).
#
# Normes Gaia :
#   - AUCUN chemin en dur : journal sous $env:GAIA_BASE\logs (portable),
#     repli $env:TEMP. Les cles de registre sont le SUJET du script
#     (meme approche que scripts/audit/audit_security.py).
#   - FR (messages + journal).
#   - Encodage ASCII strict : compatible Windows PowerShell 5.1 (les .ps1
#     sans BOM sont lus en ANSI).
#
# Usage (admin requis) :
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts/security/disable_llmnr.ps1
#
# Exit code : 0 = succes (ou deja applique), 1 = echec fatal (LLMNR).

$ErrorActionPreference = 'Stop'

# --- journal portable (aucun chemin en dur) ---
$script:LogFile = $null
$script:Fatal = $false

function Write-Log {
    param([string]$Message)
    $line = "[{0}] {1}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $Message
    Write-Output $line
    if ($script:LogFile) {
        try { Add-Content -Path $script:LogFile -Value $line -Encoding UTF8 }
        catch { }  # journal non critique : ne jamais bloquer le script
    }
}

function Init-Log {
    $dir = $null
    if ($env:GAIA_BASE) { $dir = Join-Path $env:GAIA_BASE 'logs' }
    if (-not $dir) { $dir = $env:TEMP }
    try {
        if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Path $dir | Out-Null }
        $script:LogFile = Join-Path $dir 'disable_llmnr.log'
    } catch {
        $script:LogFile = $null  # pas de journal => sortie console seulement
    }
}

# --- (a) LLMNR : EnableMulticast=0 (cle de politique) ---
function Set-LLMNR {
    $key = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows NT\DNSClient'
    if (-not (Test-Path -LiteralPath $key)) {
        New-Item -Path $key -Force | Out-Null
        Write-Log "LLMNR : creation de la cle de politique $key"
    }
    $current = (Get-ItemProperty -LiteralPath $key -Name EnableMulticast -ErrorAction SilentlyContinue).EnableMulticast
    if ($current -eq 0) {
        Write-Log 'LLMNR : EnableMulticast deja a 0 (idempotent, rien a faire)'
    } else {
        Set-ItemProperty -LiteralPath $key -Name EnableMulticast -Value 0 -Type DWord
        Write-Log 'LLMNR : EnableMulticast=0 applique (HKLM\SOFTWARE\Policies\Microsoft\Windows NT\DNSClient)'
    }
}

# --- (b) NetBIOS over TCP/IP : TcpipNetbiosOptions=2 sur chaque interface ---
function Set-NetBIOS {
    $interfaces = Get-WmiObject Win32_NetworkAdapterConfiguration | Where-Object { $_.IPEnabled }
    if (-not $interfaces) {
        Write-Log 'NetBIOS : aucune interface IP-enabled trouvee'
        return
    }
    $nbFail = 0
    foreach ($iface in $interfaces) {
        $name = $iface.Description
        try {
            $result = $iface.SetTcpipNetbiosOptions(2)
            $rc = $result.ReturnValue
        } catch {
            $rc = -1
        }
        if ($rc -eq 0) {
            Write-Log "NetBIOS : $name -> TcpipNetbiosOptions=2 (desactive)"
        } else {
            $nbFail++
            Write-Log "NetBIOS : $name -> ECHEC SetTcpipNetbiosOptions (ReturnValue=$rc)"
        }
    }
    if ($nbFail -gt 0) {
        Write-Log "NetBIOS : $nbFail interface(s) en echec (verifier les adaptateurs virtuels)"
    }
}

# --- deroulement ---
Init-Log
Write-Log '=== Volume 44 : desactivation LLMNR / NetBIOS ==='
Write-Log ("Machine : " + $env:COMPUTERNAME)

try {
    Set-LLMNR
} catch {
    $script:Fatal = $true
    Write-Log ("ECHEC FATAL LLMNR : " + $_.Exception.Message)
}

try {
    Set-NetBIOS
} catch {
    Write-Log ("ERREUR NetBIOS : " + $_.Exception.Message)
}

Write-Log '=== Volume 44 : termine ==='
if ($script:Fatal) { exit 1 }
exit 0
