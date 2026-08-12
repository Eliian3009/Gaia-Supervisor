# Gaia-Opal V1000 — Installeur natif Windows (PS5.1)
# Trust=0 — aucun secret, aucune dépendance externe
# Usage : powershell -ExecutionBypass -File install_gaia_opal.ps1

param(
    [string]$SourceDir = "$env:USERPROFILE\Desktop\Gaia-Opal",
    [string]$InstallDir = "$env:LOCALAPPDATA\Gaia-Opal",
    [switch]$Uninstall,
    [switch]$Quiet
)

# ── Pré-checks ──
if ($Uninstall) {
    Write-Host "[Gaia-Opal] Désinstallation..."
    if (Test-Path $InstallDir) {
        Remove-Item -Recurse -Force "$InstallDir\*"
        Remove-Item -Recurse -Force $InstallDir
        Write-Host "[OK] Supprimé: $InstallDir"
    }
    # Remove shortcuts
    $desktopLink = "$env:USERPROFILE\Desktop\Gaia-Opal.lnk"
    if (Test-Path $desktopLink) { Remove-Item $desktopLink; Write-Host "[OK] Shortcut supprimé" }
    # Remove Start Menu entry
    $startLink = "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Gaia-Opal.lnk"
    if (Test-Path $startLink) { Remove-Item $startLink; Write-Host "[OK] Start Menu supprimé" }
    Write-Host "[Gaia-Opal] Désinstallation complétée."
    exit 0
}

# ── Vérification source ──
$exe = "$SourceDir\Gaia-Opal-10.0.0-opal-gaiafinal.exe"
if (-not (Test-Path $exe)) {
    Write-Host "[ERROR] Exécutable introuvable: $exe"
    Write-Host "→ Lance d'abord le build PyInstaller: dist/Gaia-Opal-10.0.0-opal-gaiafinal/"
    exit 1
}

# ── Installation (user-level, zero UAC) ──
Write-Host "[Gaia-Opal V1000] Installation depuis Bureau → LocalAppData..."
Write-Host "  Source : $SourceDir"
Write-Host "  Dest   : $InstallDir"
Write-Host "  Trust  : Trust=0 (aucune élévation UAC, aucun secret)"

# Create install dir
if (-not (Test-Path $InstallDir)) {
    New-Item -ItemType Directory -Path $InstallDir | Out-Null
}

# Copy — 70MB
Write-Host "[...] Copie des fichiers (70MB)..."
Copy-Item -Path "$SourceDir\*" -Destination $InstallDir -Recurse -Force
Write-Host "[OK] Fichiers copiés"

# ── Raccourci Bureau (trust opt-in) ──
if (-not $Quiet) {
    $WshShell = New-Object -ComObject WScript.Shell
    $desktop = [Environment]::GetFolderPath("Desktop")
    $shortcutPath = "$desktop\Gaia-Opal.lnk"
    $shortcut = $WshShell.CreateShortcut($shortcutPath)
    $shortcut.TargetPath = "$InstallDir\Gaia-Opal-10.0.0-opal-gaiafinal.exe"
    $shortcut.WorkingDirectory = $InstallDir
    $shortcut.WindowStyle = 1
    $shortcut.IconLocation = "$InstallDir\Gaia-Opal-10.0.0-opal-gaiafinal.exe, 0"
    $shortcut.Save()
    Write-Host "[OK] Raccourci créé: $shortcutPath"
}

# ── Status ──
Write-Host ""
Write-Host "========================================"
Write-Host " [OK] Gaia-Opal V1000 — INSTALLATION RÉUSSIE"
Write-Host "========================================"
Write-Host " Répertoire : $InstallDir"
Write-Host " Exécutable : $InstallDir\Gaia-Opal-10.0.0-opal-gaiafinal.exe"
Write-Host " Mesh RF45   : UDP 224.0.0.150 port 15050 sur reseau 10.0.0.x/24"
Write-Host " Monitoring  : HTTP 127.0.0.1:5500/health"
Write-Host " Trust       : Trust=0 — aucun secret"
Write-Host "========================================"
