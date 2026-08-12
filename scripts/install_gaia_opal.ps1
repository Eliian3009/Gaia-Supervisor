#!/usr/bin/env pwsh
# Gaia-Opal V1600 — Installateur PS5.1 natif (zero UAC)
# Install dans %LOCALAPPDATA%\Gaia-Opal, crée raccourci Bureau + lanceur
#
# Usage : powershell -executionpolicy bypass -file install_gaia_opal.ps1

param(
    [string]$Source = "",               # dist/Gaia-Opal-10.0.0-opal-gaiafinal (ou .zip déployé)
    [string]$Dest   = "$env:LOCALAPPDATA\Gaia-Opal",
    [switch]$Launch,
    [switch]$Startup
)

$ErrorActionPreference = 'Stop'
$APP_NAME = "Gaia-Opal V1600"
$EXE_NAME = "Gaia-Opal-10.0.0-opal-gaiafinal.exe"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  $APP_NAME — Installateur (zero UAC)" -ForegroundColor Cyan
Write-Host "========================================"

# 1. Source = dossier script s'il n'est pas passé
if (-not $Source) {
    $ScriptDir = Split-Path $MyInvocation.MyCommand.Path -Parent
    $Source = "$ScriptDir\dist\Gaia-Opal-10.0.0-opal-gaiafinal"
}
if (-not (Test-Path $Source)) {
    Write-Host "[ERROR] Source introuvable : $Source" -ForegroundColor Red
    exit 1
}

# 2. Dest
if (-not (Test-Path $Dest)) {
    Write-Host "[1/4] Création $Dest" -ForegroundColor Yellow
    New-Item -ItemType Directory -Path $Dest -Force | Out-Null
}

# 3. Copie build signé + _internal
Write-Host "[2/4] Copie Gaia-Opal (build signé V1600)" -ForegroundColor Yellow
Copy-Item -Path "$Source\*" -Destination $Dest -Recurse -Force
Copy-Item -Path "$Source\$EXE_NAME" -Destination "$Dest\$APP_NAME.exe" -Force
Copy-Item -Path "$Source\Gaia-Opal-10.0.0-opal-gaiafinal-signed.exe" -Destination "$Dest\Gaia-Opal-signed.exe" -Force

# 4. Raccourci Bureau
$Desktop = [Environment]::GetFolderPath("Desktop")
$LnkPath = "$Desktop\Gaia-Opal V1600.lnk"
$Target = "$Dest\Gaia-Opal V1600.exe"
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut($LnkPath)
$Shortcut.TargetPath = $Target
$Shortcut.WorkingDirectory = $Dest
$Shortcut.WindowStyle = 1  # fenêtré
$Shortcut.Description = "$APP_NAME — IA locale edge + vision (Trust=0)"
$Shortcut.IconLocation = "$Target,0"
$Shortcut.Save()
Write-Host "[3/4] Raccourci Bureau : $LnkPath" -ForegroundColor Green

# 5. Lancement au démarrage (optionnel)
if ($Startup) {
    $StartupDir = "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Startup"
    Copy-Item -Path $LnkPath -Destination "$StartupDir\Gaia-Opal V1600.lnk" -Force
    Write-Host "[4/4] Démarrage auto activé" -ForegroundColor Green
} else {
    Write-Host "[4/4] Démarrage auto (option) : -Startup pour activer" -ForegroundColor Gray
}

# 6. Lancer ?
if ($Launch) {
    Start-Process -FilePath $Target -WorkingDirectory $Dest
    Write-Host "🚀 $APP_NAME lancé !" -ForegroundColor Green
}

Write-Host ""
Write-Host "✅ Installation terminée :" -ForegroundColor Green
Write-Host "  Dossier : $Dest"
Write-Host "  EXE     : $Target"
Write-Host "  Bureau  : $LnkPath"
