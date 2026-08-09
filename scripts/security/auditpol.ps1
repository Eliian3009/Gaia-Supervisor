# Volume 49 - Auditpol : audit Windows (connexions, comptes, acces) - PS 5.1
#
# Objectif (docs/roadmap/volet-05-securite.md, Volume 49) : savoir qui a
# fait quoi, quand. Ce script active la politique d'audit Windows :
#   (a) echecs de connexion     -> sous-categorie "Logon"                /failure:enable
#   (b) changements de comptes  -> "User Account Management"             /success:enable /failure:enable
#   (c) acces aux fichiers      -> "Detailed File Share"                 /failure:enable
#
# Sous Windows francais, les noms de sous-categories sont localises
# ("Ouverture de session", "Gestion des comptes d'utilisateur",
# "Partage de fichiers detaille", ...) : on tente le nom anglais d'abord,
# puis on retombe sur le GUID officiel de la sous-categorie (independant
# de la langue, cf. documentation Microsoft "Audit subcategories").
#
# Normes Gaia :
#   - AUCUN chemin en dur : journal sous $env:GAIA_BASE\logs (portable),
#     repli $env:TEMP. Aucun port / IP en dur.
#   - FR sans accents (ASCII strict : compatible PowerShell 5.1, un .ps1
#     sans BOM est lu en ANSI).
#   - Admin requis : detection explicite avant toute modification.
#   - Idempotent : relancer sans effet de bord, chaque action est loggee.
#
# Usage (admin requis) :
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts/security/auditpol.ps1
#
# Exit code : 0 = politique d'audit activee ; 1 = echec (admin manquant ou
# sous-categorie inchangee).

$ErrorActionPreference = 'Stop'

$script:LogFile = $null
$script:Fatal = $false

# GUID officiels des sous-categories d'audit (stables, documentation Microsoft)
$script:LogonGuid             = '{0CCE9210-69AE-11D9-BED3-505054503030}'
$script:UserMgmtGuid          = '{0CCE9235-69AE-11D9-BED3-505054503030}'
$script:DetailedFileShareGuid = '{0CCE9244-69AE-11D9-BED3-505054503030}'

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
        $script:LogFile = Join-Path $dir 'auditpol.log'
    } catch {
        $script:LogFile = $null  # pas de journal => sortie console seulement
    }
}

# Detection elevation (UAC) : un token filtre n'est PAS administrateur.
function Test-IsAdmin {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($identity)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

# Applique auditpol /set sur une sous-categorie : nom anglais d'abord,
# GUID ensuite (fallback pour les systemes non anglais).
# $Flags : tableau ex. @('/failure:enable')
function Set-AuditSubcategory {
    param(
        [string]$Name,
        [string]$Guid,
        [string[]]$Flags
    )
    $ok = $false
    foreach ($selector in @(('/subcategory:"' + $Name + '"'), ('/subcategory:"' + $Guid + '"'))) {
        $rc = -1
        try {
            $argsList = @('/set', $selector) + $Flags
            & auditpol @argsList 2>&1 | Out-Null
            $rc = $LASTEXITCODE
        } catch {
            $rc = -1  # auditpol introuvable ou erreur d'appel
        }
        if ($rc -eq 0) {
            Write-Log ("OK   : " + $Name + " activee (" + ($Flags -join ' ') + ")")
            $ok = $true
            break
        }
        Write-Log ("tentative echouee (rc=" + $rc + ") : " + $selector)
    }
    if (-not $ok) {
        $script:Fatal = $true
        Write-Log ("ECHEC : sous-categorie inchangee : " + $Name)
    }
}

# --- deroulement ---
Init-Log
Write-Log '=== Volume 49 : Auditpol (audit logs Windows) ==='
Write-Log ("Machine : " + $env:COMPUTERNAME)

if (-not (Test-IsAdmin)) {
    Write-Log 'ECHEC : privileges administrateur requis (relancer en elevation)'
    exit 1
}

Set-AuditSubcategory -Name 'Logon' -Guid $script:LogonGuid -Flags @('/failure:enable')
Set-AuditSubcategory -Name 'User Account Management' -Guid $script:UserMgmtGuid -Flags @('/success:enable', '/failure:enable')
Set-AuditSubcategory -Name 'Detailed File Share' -Guid $script:DetailedFileShareGuid -Flags @('/failure:enable')

Write-Log '=== Volume 49 : termine ==='
if ($script:Fatal) { exit 1 }
exit 0
