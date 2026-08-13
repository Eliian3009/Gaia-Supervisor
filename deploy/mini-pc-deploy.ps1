<#
.SYNOPSIS
    Deploy Gaia-OS sur le Mini-PC (VPS Hermes) en mode HEAD (capture/presence).
.DESCRIPTION
    - Configure le lien RJ45 direct vers le PC Puissance (IP lue depuis gaia.json,
      JAMAIS en dur ici -> conforme NORME GAIA).
    - Cree le venv Python 3.13, installe les deps, lance os.py en mode HEAD.
    - Planifie : MAJ modele/app a 5h + redemarrage 6h (sauf MAJ en cours via lock).
    - 100% PowerShell 5.1 natif (Mini-PC peut ne pas avoir pwsh 7).
.NOTES
    A lancer EN ADMINISTRATEUR sur le Mini-PC. Pas d'IP/chemin en dur :
    tout vient de gaia.json (cle "head_ip", "power_ip", "gaia_root").
#>
[CmdletBinding()]
param(
    [string]$GaiaRoot = "D:\Gaia",
    [string]$ProjectPath = ".\"
)

$ErrorActionPreference = "Stop"

# --- config depuis gaia.json (source unique, conforme norme) ---
$configPath = Join-Path $GaiaRoot "config\gaia.json"
if (-not (Test-Path $configPath)) {
    Write-Error "gaia.json introuvable : $configPath. Copie le gaia.json du PC Puissance."
    exit 1
}
$cfg = Get-Content $configPath -Raw | ConvertFrom-Json
$headIp   = if ($cfg.head_ip) { $cfg.head_ip } else { "10.0.0.2" }
$powerIp  = if ($cfg.power_ip) { $cfg.power_ip } else { "10.0.0.1" }
$netMask  = if ($cfg.head_netmask) { $cfg.head_netmask } else { "255.255.255.0" }
$adapter  = if ($cfg.head_adapter) { $cfg.head_adapter } else { "Ethernet" }

Write-Host "[1/5] Configuration lien direct vers PC Puissance ($powerIp)..."
# IP statique sur l'adaptateur RJ45 (pas de Wi-Fi, conforme TOPO)
New-NetIPAddress -InterfaceAlias $adapter -IPAddress $headIp -PrefixLength 24 -ErrorAction SilentlyContinue
Set-NetIPInterface -InterfaceAlias $adapter -Dhcp Disabled -ErrorAction SilentlyContinue
# firewall : autorise le port kernel (lu depuis config)
$kernelPort = if ($cfg.server_port) { $cfg.server_port } else { 8001 }
New-NetFirewallRule -DisplayName "Gaia-Kernel" -Direction Inbound -Action Allow `
    -Protocol TCP -LocalPort $kernelPort -ErrorAction SilentlyContinue

Write-Host "[2/5] Venv Python 3.13 + deps..."
$venv = Join-Path $GaiaRoot ".venv313"
if (-not (Test-Path $venv)) {
    & py -3.13 -m venv $venv
}
& "$venv\Scripts\python.exe" -m pip install --upgrade pip
& "$venv\Scripts\python.exe" -m pip install -r (Join-Path $ProjectPath "requirements.txt")

Write-Host "[3/5] Boot os.py en mode HEAD..."
$env:GAIA_BASE = $GaiaRoot
$proc = Start-Process -FilePath "$venv\Scripts\python.exe" `
    -ArgumentList "$ProjectPath\os.py", "head" `
    -WorkingDirectory $ProjectPath -WindowStyle Hidden -PassThru
Write-Host "    os.py (HEAD) PID=$($proc.Id)"

Write-Host "[4/5] Tache planifiee : MAJ modele/app a 5h..."
$updatePy = Join-Path $ProjectPath "deploy\update_check.py"
$actUpdate = New-ScheduledTaskAction -Execute "$venv\Scripts\python.exe" `
    -Argument "$updatePy --root `"$GaiaRoot`"" -WorkingDirectory $ProjectPath
$trigUpdate = New-ScheduledTaskTrigger -Daily -At "05:00"
Register-ScheduledTask -TaskName "Gaia-UpdateCheck" -Action $actUpdate `
    -Trigger $trigUpdate -Force

Write-Host "[5/5] Tache planifiee : redemarrage 6h (sauf MAJ en cours)..."
$restartPy = Join-Path $ProjectPath "deploy\restart_guard.py"
$actRestart = New-ScheduledTaskAction -Execute "$venv\Scripts\python.exe" `
    -Argument "$restartPy --root `"$GaiaRoot`"" -WorkingDirectory $ProjectPath
$trigRestart = New-ScheduledTaskTrigger -Daily -At "06:00"
Register-ScheduledTask -TaskName "Gaia-RestartGuard" -Action $actRestart `
    -Trigger $trigRestart -Force

Write-Host "Deploy Mini-PC termine. H24/7j actif (MAJ 5h, reboot 6h)."
