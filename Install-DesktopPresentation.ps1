# Install-DesktopPresentation.ps1 — Raccourcis Bureau : présentation Gaia-Opal (21 modules)
# Double-clic Creer-Bureau-Presentation.bat

$ErrorActionPreference = 'Stop'
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path

$BatInterfaces = Join-Path $Here 'Lancer-Presentation-Interfaces.bat'
$BatModules = Join-Path $Here 'Lancer-Presentation-Modules.bat'
$BatGaia = Join-Path $Here 'Lancer-GaiaOpal.bat'

foreach ($f in @($BatInterfaces, $BatModules)) {
    if (-not (Test-Path $f)) {
        Write-Host "ERREUR: $($f) introuvable" -ForegroundColor Red
        exit 1
    }
}

$IconCandidate = @(
    (Join-Path $Here 'static\gaia.ico'),
    (Join-Path $Here 'gaia.ico'),
    (Join-Path 'D:\Gaia\assets\gaia.ico'),
    (Join-Path $env:SystemRoot 'System32\shell32.dll')
) | Where-Object { Test-Path $_ } | Select-Object -First 1

$Desktop = [Environment]::GetFolderPath('Desktop')
if (-not $Desktop -or -not (Test-Path $Desktop)) {
    $Desktop = Join-Path $env:USERPROFILE 'Desktop'
}
if (-not (Test-Path $Desktop)) {
    $Desktop = Join-Path $env:USERPROFILE 'OneDrive\Desktop'
}
if (-not (Test-Path $Desktop)) {
    Write-Host "ERREUR: Bureau introuvable" -ForegroundColor Red
    exit 1
}

function New-GaiaShortcut($LnkName, $TargetBat, $Description) {
    $LnkPath = Join-Path $Desktop $LnkName
    $Wsh = New-Object -ComObject WScript.Shell
    $Shortcut = $Wsh.CreateShortcut($LnkPath)
    $Shortcut.TargetPath = $TargetBat
    $Shortcut.WorkingDirectory = $Here
    $Shortcut.WindowStyle = 7
    $Shortcut.Description = $Description
    if ($IconCandidate) {
        if ($IconCandidate -like '*.dll') {
            $Shortcut.IconLocation = "$IconCandidate,13"
        } else {
            $Shortcut.IconLocation = $IconCandidate
        }
    }
    $Shortcut.Save()
    Write-Host "Raccourci cree : $LnkPath" -ForegroundColor Green
    return $LnkPath
}

New-GaiaShortcut 'Gaia-Opal — Interfaces 21 modules.lnk' $BatInterfaces 'Gaia-Opal — Wireframes UI des 21 modules (navigateur)'
New-GaiaShortcut 'Gaia-Opal — Presentation modules.lnk' $BatModules 'Gaia-Opal — Présentation utilisateur des 21 modules'
if (Test-Path $BatGaia) {
    New-GaiaShortcut 'Gaia-Opal — Lancer app.lnk' $BatGaia 'Gaia-Opal — Application bureau native'
}

# Dossier présentation sur le Bureau (copie locale pour consultation hors repo)
$DestFolder = Join-Path $Desktop 'Gaia-Opal-Presentation'
$SrcFolder = Join-Path $Here 'docs\presentation'
if (Test-Path $SrcFolder) {
    if (Test-Path $DestFolder) { Remove-Item $DestFolder -Recurse -Force }
    Copy-Item -Path $SrcFolder -Destination $DestFolder -Recurse -Force
    Write-Host "Dossier copie : $DestFolder" -ForegroundColor Green
}

# PDF + JPEG sur le Bureau (formats visibles)
$Exports = Join-Path $Here 'docs\presentation\exports'
if (Test-Path $Exports) {
    foreach ($f in @(
        'Gaia-Opal-Presentation-Ergonomie.pdf',
        'Gaia-Opal-Tuto-Fonctionnement.pdf',
        'Gaia-Opal-Presentation-Famille.pdf',
        'Gaia-Opal-Presentation-Entreprise.pdf',
        'Gaia-Opal-Tuto-Modes.pdf',
        'Gaia-Opal-Modes-Novice-Expert.pdf',
        'Gaia-Opal-Interfaces-21-modules.pdf',
        'Gaia-Opal-Presentation-Modules.pdf',
        'Gaia-Opal-Cartographie-21-modules.jpg',
        'Gaia-Opal-Shell-3-colonnes.jpg',
        'Gaia-Opal-Ergonomie-page-01.jpg',
        'Gaia-Opal-Modes-page-01.jpg',
        'Gaia-Opal-Interfaces-page-01.jpg'
    )) {
        $src = Join-Path $Exports $f
        if (Test-Path $src) {
            Copy-Item $src (Join-Path $Desktop $f) -Force
            Write-Host "Copie Bureau : $f" -ForegroundColor Green
        }
    }
}

# Lanceurs .cmd de secours
@"
@echo off
start "" "$BatInterfaces"
"@ | Set-Content -Path (Join-Path $Desktop 'Gaia-Opal-Interfaces.cmd') -Encoding ASCII

@"
@echo off
start "" "$BatModules"
"@ | Set-Content -Path (Join-Path $Desktop 'Gaia-Opal-Presentation.cmd') -Encoding ASCII

Write-Host ""
Write-Host "OK — Sur ton Bureau :" -ForegroundColor Cyan
Write-Host "  • Gaia-Opal — Interfaces 21 modules.lnk"
Write-Host "  • Gaia-Opal — Presentation modules.lnk"
Write-Host "  • Dossier Gaia-Opal-Presentation\"
Write-Host ""
exit 0
