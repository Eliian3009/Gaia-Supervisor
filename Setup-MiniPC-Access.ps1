<# 
.SYNOPSIS  Setup Mini-PC pour accès depuis machine puissance (10.0.0.1) via RJ45
.DESCRIPTION
  A LANCER EN ADMINISTRATEUR sur le Mini-PC.
  1. Crée partage SMB C:\Gaia -> \\MINIPC\Gaia
  2. Active WinRM (PowerShell Remoting) + TrustedHosts 10.0.0.1
  3. Ouvre firewall nécessaire
#>
$ErrorActionPreference = 'Continue'
$PuissanceIP = '10.0.0.1'
$SharePath = "C:\Gaia"
$ShareName = "Gaia"

Write-Host "=== SETUP MINI-PC (admin requis) ===" -ForegroundColor Cyan

# 1) PARTAGE SMB
Write-Host "`n[1/2] Partage SMB $ShareName..." -ForegroundColor Yellow
if (-not (Test-Path $SharePath)) { New-Item -ItemType Directory -Path $SharePath -Force | Out-Null }
Get-SmbShare -Name $ShareName -ErrorAction SilentlyContinue | Remove-SmbShare -Force -ErrorAction SilentlyContinue
New-SmbShare -Name $ShareName -Path $SharePath -FullAccess "Everyone" -ErrorAction Stop | Out-Null
Enable-NetFirewallRule -DisplayGroup "File and Printer Sharing" -ErrorAction SilentlyContinue
Write-Host "  [OK] Partage \\$env:COMPUTERNAME\$ShareName pret"

# 2) WINRM (PowerShell Remoting)
Write-Host "`n[2/2] WinRM + TrustedHosts $PuissanceIP..." -ForegroundColor Yellow
Set-Service -Name WinRM -StartupType Automatic -ErrorAction SilentlyContinue
Start-Service -Name WinRM -ErrorAction SilentlyContinue
winrm quickconfig -quiet -force 2>$null
Set-Item WSMan:\localhost\Client\TrustedHosts -Value $PuissanceIP -Force -ErrorAction Stop
Set-Item WSMan:\localhost\Service\AllowUnencrypted -Value $true -Force -ErrorAction Stop
Enable-NetFirewallRule -DisplayGroup "Windows Remote Management" -ErrorAction SilentlyContinue
Write-Host "  [OK] WinRM configure (TrustedHosts=10.0.0.1)"

Write-Host "`n=== FIN ===`nDepuis puissance (10.0.0.1) :`n  net use Z: \\10.0.0.2\Gaia`n  Enter-PSSession -ComputerName 10.0.0.2 -Credential (Get-Credential)" -ForegroundColor Cyan
Read-Host "Entree pour fermer"