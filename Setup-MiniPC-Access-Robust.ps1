<#
.SYNOPSIS  Setup Mini-PC robuste (partage SMB + WinRM) - a lancer EN ADMIN sur Mini-PC
.DESCRIPTION
  Version avec try/catch complet + messages d'erreur explicites.
  Pre-requis: cable RJ45 branche, IP 10.0.0.2/24 configuree sur interface RJ45.
#>
$ErrorActionPreference = 'Stop'
$PuissanceIP = '10.0.0.1'
$SharePath = "C:\Gaia"
$ShareName = "Gaia"

function Write-Step { param($msg) Write-Host "`n>>> $msg" -ForegroundColor Cyan }
function Write-Ok   { param($msg) Write-Host "   [OK] $msg" -ForegroundColor Green }
function Write-Err  { param($msg) Write-Host "   [ERREUR] $msg" -ForegroundColor Red }
function Write-Warn { param($msg) Write-Host "   [WARN] $msg" -ForegroundColor Yellow }

# Verifier admin
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Err "CE SCRIPT DOIT ETRE LANCE EN ADMINISTRATEUR (clic droit -> Exécuter en tant qu'administrateur)"
    Read-Host "Entree pour quitter"; exit 1
}

Write-Host "=== SETUP MINI-PC ROBUSTE (admin confirmee) ===" -ForegroundColor Cyan

# ---------------------------------------------------------
# 1) PARTAGE SMB
# ---------------------------------------------------------
Write-Step "1/2 PARTAGE SMB $ShareName sur $SharePath"
try {
    if (-not (Test-Path $SharePath)) {
        New-Item -ItemType Directory -Path $SharePath -Force | Out-Null
        Write-Ok "Dossier cree: $SharePath"
    } else { Write-Ok "Dossier existe: $SharePath" }

    # Supprime ancien partage
    $old = Get-SmbShare -Name $ShareName -ErrorAction SilentlyContinue
    if ($old) { $old | Remove-SmbShare -Force -ErrorAction Stop; Write-Ok "Ancien partage supprime" }

    # Cree partage (Everyone Full pour reseau local prive)
    New-SmbShare -Name $ShareName -Path $SharePath -FullAccess "Everyone" -ErrorAction Stop | Out-Null
    Write-Ok "Partage $ShareName cree (\\$env:COMPUTERNAME\$ShareName)"

    # Firewall partage fichiers
    Enable-NetFirewallRule -DisplayGroup "File and Printer Sharing" -ErrorAction SilentlyContinue
    Write-Ok "Firewall partage fichiers active"

    # Test local
    if (Test-Path "\\$env:COMPUTERNAME\$ShareName") { Write-Ok "Test local OK" }
    else { Write-Warn "Test local echoue (droits?)" }
}
catch { Write-Err "Partage SMB: $($_.Exception.Message)" }

# ---------------------------------------------------------
# 2) WINRM (PowerShell Remoting)
# ---------------------------------------------------------
Write-Step "2/2 WINRM + TrustedHosts $PuissanceIP"
try {
    # Service WinRM
    Set-Service -Name WinRM -StartupType Automatic -ErrorAction Stop
    Start-Service -Name WinRM -ErrorAction Stop
    Write-Ok "Service WinRM demarre (auto)"

    # Configuration WinRM (listener HTTP)
    $out = winrm quickconfig -quiet -force 2>&1
    if ($LASTEXITCODE -eq 0) { Write-Ok "winrm quickconfig OK" }
    else { Write-Warn "winrm quickconfig: $out" }

    # TrustedHosts
    Set-Item WSMan:\localhost\Client\TrustedHosts -Value $PuissanceIP -Force -ErrorAction Stop
    Write-Ok "TrustedHosts = $PuissanceIP"

    # AllowUnencrypted (reseau prive RJ45)
    Set-Item WSMan:\localhost\Service\AllowUnencrypted -Value $true -Force -ErrorAction Stop
    Write-Ok "AllowUnencrypted = true"

    # Firewall WinRM
    Enable-NetFirewallRule -DisplayGroup "Windows Remote Management" -ErrorAction SilentlyContinue
    Write-Ok "Firewall WinRM active"

    # Test listener
    $listeners = @(winrm enumerate winrm/config/Listener 2>$null)
    Write-Ok "Listeners WinRM: $($listeners.Count)"
}
catch { Write-Err "WinRM: $($_.Exception.Message)" }

# ---------------------------------------------------------
# RESUME FINAL
# ---------------------------------------------------------
Write-Host "`n=== RESUME ===" -ForegroundColor Cyan
$share = Get-SmbShare -Name $ShareName -ErrorAction SilentlyContinue
if ($share) { Write-Ok "Partage SMB: \\$env:COMPUTERNAME\$ShareName -> $($share.Path)" } else { Write-Err "Partage SMB: ABSENT" }

$svc = Get-Service WinRM -ErrorAction SilentlyContinue
if ($svc -and $svc.Status -eq 'Running') { Write-Ok "WinRM service: RUNNING" } else { Write-Err "WinRM service: ARRETE/ABSENT" }

try { $th = Get-Item WSMan:\localhost\Client\TrustedHosts -ErrorAction Stop; Write-Ok "TrustedHosts: $($th.Value)" } catch { Write-Err "TrustedHosts: non configure" }

Write-Host "`n=== DEPUIS PUISSANCE (10.0.0.1) ===" -ForegroundColor Cyan
Write-Host "  net use Z: \\10.0.0.2\Gaia"
Write-Host "  Enter-PSSession -ComputerName 10.0.0.2 -Credential (Get-Credential)"
Write-Host ""
Read-Host "Entree pour fermer"