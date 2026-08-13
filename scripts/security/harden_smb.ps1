<#
.SYNOPSIS
    Volume 43 - Hardening SMB / RDP / IIS (idempotent, PowerShell 5.1 natif).

.DESCRIPTION
    Applique (ou re-applique apres update Windows / reboot) le durcissement
    des protocoles legacy, cf. docs/roadmap/volet-05-securite.md Volume 43 :

      (a) SMBv1  : Disable-WindowsOptionalFeature SMB1Protocol + registre
                   LanmanServer\Parameters SMB1=0 (source de verite de
                   l'audit Volume 41) ;
      (b) SMB    : RequireSecuritySignature=1 (signature obligatoire) et
                   EncryptData=1 (chiffrement SMB3 obligatoire) ;
      (c) RDP    : fDenyTSConnections=1 (acces distant refuse) + arret du
                   service TermService s'il tourne ;
      (d) IIS    : W3SVC et WAS passes en Disabled + arretes.

    IDEMPOTENT : chaque etape verifie l'etat courant avant d'ecrire ; relancer
    le script est sans danger (rien ne casse, les valeurs sont re-posees
    seulement si necessaire). Sortie 0 si tout est OK, 1 si une etape a echoue.

.NOTES
    A LANCER EN ADMINISTRATEUR (clic droit -> "Executer en tant
    qu'administrateur") : les ecritures HKLM + DISM l'exigent. L'elevation UAC
    depuis un outil automatise echoue, c'est pour cela que ce script est
    prevu pour etre lance manuellement par l'utilisateur.
    PowerShell 5.1 natif : aucun module externe, aucune syntaxe pwsh7.
    ASCII pur volontairement (compatibilite PS 5.1 sans BOM).

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\security\harden_smb.ps1
#>
[CmdletBinding()]
param()

$ErrorActionPreference = 'Continue'

$script:erreurs = @()

function Write-Etape {
    param([string]$Msg)
    Write-Host ("[V43] " + $Msg)
}

function Write-Erreur {
    param([string]$Msg)
    $script:erreurs = @($script:erreurs) + $Msg
    Write-Host ("[V43][ERREUR] " + $Msg) -ForegroundColor Red
}

# --- Garde-fou : detection admin (les ecritures echoueront sinon) -----------
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "[V43][AVERTISSEMENT] Non lance en administrateur : les ecritures registre/DISM vont echouer. Relancez en admin." -ForegroundColor Yellow
}

Write-Etape "=== Hardening SMB / RDP / IIS (idempotent) ==="

# --- (a) SMBv1 : desactivation de la fonctionnalite + registre SMB1=0 ------
Write-Etape "SMBv1 : desactivation"
try {
    $feat = Get-WindowsOptionalFeature -Online -FeatureName SMB1Protocol -ErrorAction Stop
    if ($feat.State -eq 'Enabled') {
        Disable-WindowsOptionalFeature -Online -FeatureName SMB1Protocol -NoRestart -ErrorAction Stop | Out-Null
        Write-Etape "  SMB1Protocol desactive (un restart peut etre necessaire pour la fonctionnalite)"
    } else {
        Write-Etape "  SMB1Protocol deja desactive (etat: $($feat.State))"
    }
} catch {
    Write-Erreur "Disable-WindowsOptionalFeature SMB1Protocol : $($_.Exception.Message)"
}

# Registre SMB1=0 : source de verite du check audit V41 (SMB1=0)
try {
    $p = 'HKLM:\System\CurrentControlSet\Services\LanmanServer\Parameters'
    $v = (Get-ItemProperty -Path $p -Name SMB1 -ErrorAction SilentlyContinue).SMB1
    if ($null -eq $v -or $v -ne 0) {
        New-ItemProperty -Path $p -Name SMB1 -Value 0 -PropertyType DWord -Force -ErrorAction Stop | Out-Null
        Write-Etape "  Registre LanmanServer\Parameters SMB1 = 0 (pose)"
    } else {
        Write-Etape "  Registre LanmanServer\Parameters SMB1 deja = 0"
    }
} catch {
    Write-Erreur "Registre SMB1 : $($_.Exception.Message)"
}

# --- (b) SMB : signature + chiffrement obligatoires -------------------------
Write-Etape "SMB : RequireSecuritySignature=1 et EncryptData=1"
$smbParams = 'HKLM:\System\CurrentControlSet\Services\LanmanServer\Parameters'
foreach ($pair in @(@{ N = 'RequireSecuritySignature'; V = 1 }, @{ N = 'EncryptData'; V = 1 })) {
    try {
        $cur = (Get-ItemProperty -Path $smbParams -Name $pair.N -ErrorAction SilentlyContinue).$($pair.N)
        if ($null -eq $cur -or $cur -ne $pair.V) {
            Set-ItemProperty -Path $smbParams -Name $pair.N -Value $pair.V -PropertyType DWord -Force -ErrorAction Stop
            Write-Etape ("  " + $pair.N + " = " + $pair.V + " (pose)")
        } else {
            Write-Etape ("  " + $pair.N + " deja = " + $cur)
        }
    } catch {
        Write-Erreur ($pair.N + " : " + $_.Exception.Message)
    }
}

# --- (c) RDP : fDenyTSConnections=1 + arret TermService ---------------------
Write-Etape "RDP : fDenyTSConnections=1 (acces distant refuse)"
try {
    $rdp = 'HKLM:\System\CurrentControlSet\Control\Terminal Server'
    $cur = (Get-ItemProperty -Path $rdp -Name fDenyTSConnections -ErrorAction SilentlyContinue).fDenyTSConnections
    if ($null -eq $cur -or $cur -ne 1) {
        Set-ItemProperty -Path $rdp -Name fDenyTSConnections -Value 1 -PropertyType DWord -Force -ErrorAction Stop
        Write-Etape "  fDenyTSConnections = 1 (pose)"
    } else {
        Write-Etape "  fDenyTSConnections deja = 1"
    }
} catch {
    Write-Erreur "fDenyTSConnections : $($_.Exception.Message)"
}

# Arret du service TermService s'il tourne (fDenyTSConnections=1 ferme RDP,
# mais l'arret du service retire la surface d'attaque residuelle). On ne
# change PAS son StartupType : rouvrir RDP doit rester possible en posant
# fDenyTSConnections=0.
try {
    $ts = Get-Service -Name TermService -ErrorAction SilentlyContinue
    if ($null -eq $ts) {
        Write-Etape "  TermService absent : rien a faire"
    } elseif ($ts.Status -eq 'Running') {
        Stop-Service -Name TermService -Force -ErrorAction Stop
        Write-Etape "  TermService arrete"
    } else {
        Write-Etape "  TermService deja arrete (etat: $($ts.Status))"
    }
} catch {
    Write-Erreur "Stop TermService : $($_.Exception.Message)"
}

# --- (d) IIS : W3SVC + WAS Disabled et arretes ------------------------------
Write-Etape "IIS : W3SVC et WAS Disabled + arretes"
foreach ($svc in @('W3SVC', 'WAS')) {
    try {
        $s = Get-Service -Name $svc -ErrorAction SilentlyContinue
        if ($null -eq $s) {
            Write-Etape "  $svc absent (IIS non installe) : rien a faire"
            continue
        }
        $startType = (Get-WmiObject Win32_Service -Filter "Name='$svc'" -ErrorAction Stop).StartMode
        if ($startType -ne 'Disabled') {
            Set-Service -Name $svc -StartupType Disabled -ErrorAction Stop
            Write-Etape "  $svc passe en Disabled"
        } else {
            Write-Etape "  $svc deja Disabled"
        }
        if ($s.Status -eq 'Running') {
            Stop-Service -Name $svc -Force -ErrorAction Stop
            Write-Etape "  $svc arrete"
        } else {
            Write-Etape "  $svc deja arrete (etat: $($s.Status))"
        }
    } catch {
        Write-Erreur "$svc : $($_.Exception.Message)"
    }
}

# --- Bilan ------------------------------------------------------------------
Write-Etape "=== Bilan ==="
if ($script:erreurs.Count -gt 0) {
    Write-Host ("[V43] TERMINE AVEC " + $script:erreurs.Count + " ERREUR(S)") -ForegroundColor Red
    exit 1
}
Write-Host "[V43] OK : hardening SMB / RDP / IIS applique (idempotent)" -ForegroundColor Green
exit 0
