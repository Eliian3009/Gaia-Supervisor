<#
.SYNOPSIS
    Volume 45 - UAC & privileges (idempotent, PowerShell 5.1 natif).

.DESCRIPTION
    Applique (ou re-applique apres update Windows / reboot) la politique UAC,
    cf. docs/roadmap/volet-05-securite.md Volume 45 ("elevation maitrisee,
    jamais systematique") :

      (a) EnableLUA=1                : UAC globalement actif (deja OK sur ce
                                       poste, re-pose si un jour desactive) ;
      (b) ConsentPromptBehaviorAdmin=5 : "me demander les identifiants sur le
                                       bureau securise" - AUCUNE elevation
                                       silencieuse pour les membres du groupe
                                       Administrateurs. Valeur courante de
                                       l'audit Volume 41 : 2 (elevation sans
                                       consentement) -> faille reelle ;
      (c) FilterAdministratorToken=1 : le compte Administrateur integre recoit
                                       lui aussi un jeton filtre (standard) au
                                       logon. TRADE-OFF documente :
                                       + 0 elevation silencieuse, meme pour le
                                         compte integre (toujours un prompt
                                         UAC explicite) ;
                                       - les applications legacy lancees sous
                                         le compte integre qui exigent un jeton
                                         admin complet peuvent echouer
                                         (contournement : elevation explicite).
                                       Sur ce poste le compte integre est
                                       DESACTIVE -> impact negligeable.
      (d) Membres du groupe Administrateurs : LISTE UNIQUEMENT (jamais
                                       modifie). Critere "0 compte fantome" :
                                       seul le compte attendu doit etre ACTIF
                                       (compte integre desactive accepte).
                                       Si un autre compte actif est trouve, le
                                       script sort en 1 avec un avertissement.

    IDEMPOTENT : chaque etape verifie l'etat courant avant d'ecrire ; relancer
    le script est sans danger. Sortie 0 si tout est OK, 1 si une ecriture
    registre a echoue ou si un compte fantome est detecte.

    NB : un REBOOT est requis pour que les changements de valeurs UAC soient
    pris en compte (comportement Windows documente).

.NOTES
    A LANCER EN ADMINISTRATEUR : les ecritures HKLM l'exigent. Si le script
    n'est pas lance en admin, il avertit, liste quand meme les membres du
    groupe (lecture seule) et echoue (exit 1) sur les ecritures registre.
    PowerShell 5.1 natif : aucun module externe, aucune syntaxe pwsh7.
    ASCII pur volontairement (compatibilite PS 5.1 sans BOM).
    Journal : $env:GAIA_BASE\logs\uac.log (portable), repli $env:TEMP.

.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File scripts\security\uac.ps1
#>
[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'

$script:erreurs = @()
$script:ghost     = $false
$script:LogFile   = $null

function Write-Etape {
    param([string]$Msg)
    Write-Host ("[V45] " + $Msg)
}

function Write-Erreur {
    param([string]$Msg)
    $script:erreurs = @($script:erreurs) + $Msg
    Write-Host ("[V45][ERREUR] " + $Msg) -ForegroundColor Red
}

# --- journal portable (aucun chemin en dur, comme disable_llmnr.ps1) ---------
function Write-Log {
    param([string]$Message)
    $line = "[{0}] {1}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $Message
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
        $script:LogFile = Join-Path $dir 'uac.log'
    } catch {
        $script:LogFile = $null  # pas de journal => sortie console seulement
    }
}

# --- garde-fou : detection admin (les ecritures echoueront sinon) ------------
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "[V45][AVERTISSEMENT] Non lance en administrateur : les ecritures registre vont echouer. Relancez en admin (clic droit -> Executer en tant qu'administrateur)." -ForegroundColor Yellow
}

$uacKey = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System'

# --- setter idempotent : ne pose la valeur que si absente/differente ---------
function Set-UacDword {
    param([string]$Name, [int]$Expected, [string]$Label)
    try {
        $cur = (Get-ItemProperty -LiteralPath $uacKey -Name $Name -ErrorAction SilentlyContinue).$Name
        if ($null -ne $cur -and $cur -eq $Expected) {
            Write-Etape ("  " + $Label + " deja = " + $Expected + " (idempotent)")
        } else {
            Set-ItemProperty -LiteralPath $uacKey -Name $Name -Value $Expected -Type DWord -ErrorAction Stop
            Write-Etape ("  " + $Label + " = " + $Expected + " applique (REBOOT requis pour prise en compte)")
        }
    } catch {
        Write-Erreur ($Label + " : " + $_.Exception.Message)
    }
}

# --- (d) membres du groupe Administrateurs : LISTE UNIQUEMENT ----------------
function Get-AdminGroupMembers {
    # FR puis EN (locale independante) ; retourne la liste des noms.
    foreach ($g in @('Administrateurs', 'Administrators')) {
        $out = net localgroup $g 2>&1
        if ($LASTEXITCODE -ne 0) { continue }
        $members = @()
        $sep = $false
        foreach ($raw in $out) {
            $t = ($raw -as [string]).Trim()
            if ($t -match '^-+$') { $sep = $true; continue }
            if ($sep -and $t -and $t -notmatch '^(La commande|The command)') {
                $members += $t
            }
        }
        return ,$members
    }
    return @()
}

function Get-AccountStatus {
    # net user -> 'actif' / 'desactive' / 'inconnu' (locale FR ou EN).
    param([string]$Name)
    $u = (net user $Name 2>&1 | Out-String)
    $line = ($u -split "`r?`n" | Where-Object { $_ -match 'actif|active' } | Select-Object -First 1)
    if (-not $line) { return 'inconnu' }
    if ($line -match 'Non|No') { return 'desactive' }
    if ($line -match 'Oui|Yes') { return 'actif' }
    return 'inconnu'
}

# --- deroulement -------------------------------------------------------------
Init-Log
Write-Etape "=== UAC & privileges (idempotent) ==="
Write-Log ("Machine : " + $env:COMPUTERNAME)
Write-Log ("Admin   : " + $isAdmin)
Write-Log ("GAIA_BASE : " + $env:GAIA_BASE)

# (a) EnableLUA=1
Write-Etape "UAC : EnableLUA=1"
Set-UacDword -Name 'EnableLUA' -Expected 1 -Label 'EnableLUA'

# (b) ConsentPromptBehaviorAdmin=5 (elevation jamais silencieuse)
Write-Etape "UAC : ConsentPromptBehaviorAdmin=5"
Set-UacDword -Name 'ConsentPromptBehaviorAdmin' -Expected 5 -Label 'ConsentPromptBehaviorAdmin'

# (c) FilterAdministratorToken=1 (trade-off documente en entete)
Write-Etape "UAC : FilterAdministratorToken=1"
Set-UacDword -Name 'FilterAdministratorToken' -Expected 1 -Label 'FilterAdministratorToken'

# (d) membres du groupe Administrateurs : liste seule, detection compte fantome
Write-Etape "Groupe Administrateurs : verification des membres (LISTE UNIQUEMENT, aucune modification)"
$members = Get-AdminGroupMembers
if ($members.Count -eq 0) {
    Write-Erreur "Groupe Administrateurs introuvable (net localgroup)"
} else {
    foreach ($m in $members) {
        $st = Get-AccountStatus $m
        Write-Etape ("  membre : " + $m + " (" + $st + ")")
        Write-Log ("membre : " + $m + " (" + $st + ")")
        if ($m -eq 'sangoku') {
            if ($st -ne 'actif') {
                $script:ghost = $true
                Write-Erreur ("sangoku doit etre le seul admin ACTIF (statut trouve : " + $st + ")")
            }
        } elseif ($st -ne 'desactive') {
            # compte integre Administrateur desactive = OK ; tout autre compte
            # actif ou au statut inconnu = compte fantome (criteres Volume 45)
            $script:ghost = $true
            Write-Erreur ("compte admin non attendu ACTIF/INCONNU : " + $m + " (" + $st + ") - 0 compte fantome")
        }
    }
    if (-not $script:ghost) {
        Write-Etape "  OK : seul sangoku est actif dans le groupe Administrateurs (0 compte fantome)"
    }
}

# --- bilan -------------------------------------------------------------------
Write-Etape "=== Bilan ==="
Write-Log "=== Volume 45 : termine ==="
if ($script:erreurs.Count -gt 0) {
    Write-Host ("[V45] TERMINE AVEC " + $script:erreurs.Count + " ERREUR(S)") -ForegroundColor Red
    exit 1
}
Write-Host "[V45] OK : UAC applique (idempotent), groupe Administrateurs conforme" -ForegroundColor Green
exit 0
