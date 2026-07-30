# Install-DesktopShortcut.ps1 — Crée un raccourci Bureau « Ga-ia Opal »
# Compatible PowerShell 5.1 (Mini-PC). Double-clic ou :
#   powershell -NoProfile -ExecutionPolicy Bypass -File .\Install-DesktopShortcut.ps1
#
# Trust=0 / offline. Pointe vers Lancer-GaiaOpal.bat (hub Gaia-Opal).

$ErrorActionPreference = 'Stop'
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$Bat = Join-Path $Here 'Lancer-GaiaOpal.bat'
$IconCandidate = @(
    (Join-Path $Here 'static\gaia.ico'),
    (Join-Path $Here 'gaia.ico'),
    (Join-Path $env:SystemRoot 'System32\shell32.dll')
) | Where-Object { Test-Path $_ } | Select-Object -First 1

if (-not (Test-Path $Bat)) {
    Write-Host "ERREUR: Lancer-GaiaOpal.bat introuvable dans $Here" -ForegroundColor Red
    exit 1
}

$Desktop = [Environment]::GetFolderPath('Desktop')
if (-not $Desktop -or -not (Test-Path $Desktop)) {
    $Desktop = Join-Path $env:USERPROFILE 'Desktop'
}
$LnkPath = Join-Path $Desktop 'Ga-ia Opal.lnk'

$Wsh = New-Object -ComObject WScript.Shell
$Shortcut = $Wsh.CreateShortcut($LnkPath)
$Shortcut.TargetPath = $Bat
$Shortcut.WorkingDirectory = $Here
$Shortcut.WindowStyle = 7  # Minimized (bat disparaît vite)
$Shortcut.Description = 'Ga-ia OS — Hub Gaia-Opal (apps + outils)'
if ($IconCandidate) {
    if ($IconCandidate -like '*.dll') {
        $Shortcut.IconLocation = "$IconCandidate,13"
    } else {
        $Shortcut.IconLocation = $IconCandidate
    }
}
$Shortcut.Save()

Write-Host "Raccourci cree : $LnkPath" -ForegroundColor Green
Write-Host "Double-clic pour lancer Gaia-Opal."
exit 0
