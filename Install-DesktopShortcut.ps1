# Install-DesktopShortcut.ps1 — Raccourci Bureau « Gaia-OS »
# Double-clic Creer-Bureau-Gaia.bat OU :
#   powershell -NoProfile -ExecutionPolicy Bypass -File .\Install-DesktopShortcut.ps1
#
# Native sans :8001. Pointe vers Lancer-GaiaOpal.bat (os.py native).

$ErrorActionPreference = 'Stop'
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$Bat = Join-Path $Here 'Lancer-GaiaOpal.bat'
$IconCandidate = @(
    (Join-Path $Here 'static\gaia.ico'),
    (Join-Path $Here 'gaia.ico'),
    (Join-Path 'D:\Gaia\assets\gaia.ico'),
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
if (-not (Test-Path $Desktop)) {
    $Desktop = Join-Path $env:USERPROFILE 'OneDrive\Desktop'
}

$LnkPath = Join-Path $Desktop 'Gaia-OS.lnk'
# Alias historique
$LnkAlt = Join-Path $Desktop 'Ga-ia Opal.lnk'

$Wsh = New-Object -ComObject WScript.Shell
foreach ($path in @($LnkPath, $LnkAlt)) {
    $Shortcut = $Wsh.CreateShortcut($path)
    $Shortcut.TargetPath = $Bat
    $Shortcut.WorkingDirectory = $Here
    $Shortcut.WindowStyle = 7
    $Shortcut.Description = 'Gaia-OS — Gaia-Opal native (sans web / sans :8001)'
    if ($IconCandidate) {
        if ($IconCandidate -like '*.dll') {
            $Shortcut.IconLocation = "$IconCandidate,13"
        } else {
            $Shortcut.IconLocation = $IconCandidate
        }
    }
    $Shortcut.Save()
    Write-Host "Raccourci cree : $path" -ForegroundColor Green
}

# Petit lanceur .cmd sur le bureau (au cas où .lnk est bloqué)
$CmdPath = Join-Path $Desktop 'Gaia-OS.cmd'
@"
@echo off
start "" "$Bat"
"@ | Set-Content -Path $CmdPath -Encoding ASCII
Write-Host "Lanceur cree : $CmdPath" -ForegroundColor Green
Write-Host "Double-clic Gaia-OS sur le Bureau pour demarrer."
exit 0
