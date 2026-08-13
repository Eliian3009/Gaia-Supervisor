# Volume 46 - Defender : activation + MAJ signatures + scan rapide (PS 5.1)
#
# Objectif (docs/roadmap/volet-05-securite.md, Volume 46) : un seul AV actif,
# a jour. Ce script :
#   (a) verifie AMRunningMode=Normal (Get-MpComputerStatus) ;
#   (b) active la protection temps reel si desactivee
#       (Set-MpPreference -DisableRealtimeMonitoring $false) ;
#   (c) met a jour les signatures (Update-MpSignature) - a lancer chaque
#       semaine (manuel ou via le Planificateur de taches, cf. docs) ;
#   (d) lance un scan rapide si -Scan est passe (Start-MpScan QuickScan).
#
# Normes Gaia :
#   - AUCUN chemin en dur : journal sous $env:GAIA_BASE\logs (portable),
#     repli $env:TEMP. Aucun port / IP en dur.
#   - FR (messages + journal), encodage ASCII strict (compatible Windows
#     PowerShell 5.1 : les .ps1 sans BOM sont lus en ANSI).
#   - Idempotent : relancer sans effet de bord, chaque action est loggee.
#
# Usage (admin requis pour (b) et (c)) :
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts/security/defender.ps1
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts/security/defender.ps1 -Scan
#
# Exit code : 0 = Defender actif + signatures a jour ; 1 = echec.

param(
    [switch]$Scan
)

$ErrorActionPreference = 'Stop'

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
        $script:LogFile = Join-Path $dir 'defender.log'
    } catch {
        $script:LogFile = $null  # pas de journal => sortie console seulement
    }
}

# --- (a) mode actif (AMRunningMode=Normal) ---
function Test-DefenderMode {
    $status = Get-MpComputerStatus -ErrorAction Stop
    $mode = $status.AMRunningMode
    Write-Log ("AMRunningMode : " + $mode)
    if ($mode -ne 'Normal') {
        $script:Fatal = $true
        Write-Log ('ECHEC : AMRunningMode=' + $mode + ' (attendu Normal) - un autre AV est peut-etre actif')
    }
}

# --- (b) protection temps reel ---
function Enable-DefenderRealtime {
    $pref = Get-MpPreference -ErrorAction Stop
    if ($pref.DisableRealtimeMonitoring) {
        Set-MpPreference -DisableRealtimeMonitoring $false
        Write-Log 'Protection temps reel : reactivee (DisableRealtimeMonitoring=false)'
    } else {
        Write-Log 'Protection temps reel : deja activee (idempotent, rien a faire)'
    }
}

# --- (c) signatures ---
function Update-DefenderSignatures {
    Write-Log 'Mise a jour des signatures (Update-MpSignature)...'
    $ok = Update-MpSignature -ErrorAction Stop
    $st = (Get-MpComputerStatus).AntivirusSignatureLastUpdated
    Write-Log ("AntivirusSignatureLastUpdated : " + $st)
    if ($ok -ne $true) {
        $script:Fatal = $true
        Write-Log 'ECHEC : mise a jour des signatures (verifier la connexion reseau)'
    }
}

# --- (d) scan rapide (optionnel) ---
function Start-DefenderQuickScan {
    Write-Log 'Scan rapide (Start-MpScan QuickScan)...'
    Start-MpScan -ScanType QuickScan
    Write-Log 'Scan rapide : termine'
}

# --- deroulement ---
Init-Log
Write-Log '=== Volume 46 : Defender (activation + signatures) ==='
Write-Log ("Machine : " + $env:COMPUTERNAME)

try {
    Test-DefenderMode
} catch {
    $script:Fatal = $true
    Write-Log ("ECHEC FATAL mode Defender : " + $_.Exception.Message)
}

try {
    Enable-DefenderRealtime
} catch {
    $script:Fatal = $true
    Write-Log ("ECHEC activation temps reel : " + $_.Exception.Message)
}

try {
    Update-DefenderSignatures
} catch {
    $script:Fatal = $true
    Write-Log ("ECHEC mise a jour signatures : " + $_.Exception.Message)
}

if ($Scan) {
    try {
        Start-DefenderQuickScan
    } catch {
        Write-Log ("ERREUR scan rapide : " + $_.Exception.Message)
    }
}

Write-Log '=== Volume 46 : termine ==='
if ($script:Fatal) { exit 1 }
exit 0
