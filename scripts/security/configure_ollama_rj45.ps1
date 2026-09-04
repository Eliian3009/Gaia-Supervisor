<#
.SYNOPSIS
  Limite Ollama au lien RJ45 direct entre PC-Puissance et Mini-PC.

.DESCRIPTION
  Lit node_pc_ip, node_minipc_ip et ollama_port depuis la configuration Gaia.
  Desactive les anciennes regles entrantes Allow qui ouvrent largement le port,
  puis cree une autorisation limitee a l'adresse locale RJ45, a la source du
  Mini-PC, au profil Private et aux interfaces Wired.

  Aucun secret n'est lu ou ecrit. -Plan n'applique aucun changement.
#>
[CmdletBinding()]
param(
    [string]$ConfigPath = "",
    [switch]$Plan
)

$ErrorActionPreference = "Stop"
$RuleName = "Gaia Ollama RJ45 Mini-PC uniquement"

if (-not $ConfigPath) {
    $RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
    $Candidates = @(
        (Join-Path $RepoRoot "config\gaia.json"),
        (Join-Path $RepoRoot "gaia.json"),
        (Join-Path $RepoRoot "installer\config\gaia.windows.json")
    )
    $ConfigPath = $Candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
}

if (-not $ConfigPath -or -not (Test-Path $ConfigPath)) {
    throw "Configuration Gaia introuvable. Utilisez -ConfigPath."
}

$Cfg = Get-Content -LiteralPath $ConfigPath -Raw | ConvertFrom-Json
$LocalAddress = if ($Cfg.node_pc_ip) { [string]$Cfg.node_pc_ip } else { "10.0.0.1" }
$RemoteAddress = if ($Cfg.node_minipc_ip) { [string]$Cfg.node_minipc_ip } else { "10.0.0.2" }
$Port = if ($Cfg.ollama_port) { [int]$Cfg.ollama_port } else { 11434 }

$LocalParsed = $null
$RemoteParsed = $null
if (-not [System.Net.IPAddress]::TryParse($LocalAddress, [ref]$LocalParsed)) {
    throw "node_pc_ip invalide"
}
if (-not [System.Net.IPAddress]::TryParse($RemoteAddress, [ref]$RemoteParsed)) {
    throw "node_minipc_ip invalide"
}
if ($Port -lt 1 -or $Port -gt 65535) {
    throw "ollama_port invalide"
}

Write-Output ("OLLAMA_HOST=" + $LocalAddress + ":" + $Port)
Write-Output ("LocalAddress=" + $LocalAddress)
Write-Output ("RemoteAddress=" + $RemoteAddress)
Write-Output ("LocalPort=" + $Port)
Write-Output "InterfaceType=Wired"
Write-Output "Profile=Private"
Write-Output "Disable broad Allow rules on the Ollama port"

if ($Plan) {
    Write-Output "PLAN_ONLY: aucun changement applique"
    exit 0
}

$Identity = [Security.Principal.WindowsIdentity]::GetCurrent()
$Principal = New-Object Security.Principal.WindowsPrincipal($Identity)
if (-not $Principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw "Ce script doit etre lance en administrateur."
}

# Toute ancienne autorisation entrante visant ce port est desactivee avant de
# creer la seule regle etroite Gaia. Les regles Block ne sont jamais modifiees.
Get-NetFirewallRule -Direction Inbound -Action Allow -Enabled True -ErrorAction SilentlyContinue |
    ForEach-Object {
        $Rule = $_
        $PortFilter = $Rule | Get-NetFirewallPortFilter -ErrorAction SilentlyContinue
        if ($PortFilter -and ([string]$PortFilter.LocalPort -eq [string]$Port)) {
            Disable-NetFirewallRule -Name $Rule.Name | Out-Null
        }
    }

Remove-NetFirewallRule -DisplayName $RuleName -ErrorAction SilentlyContinue
New-NetFirewallRule `
    -DisplayName $RuleName `
    -Direction Inbound `
    -Action Allow `
    -Protocol TCP `
    -LocalPort $Port `
    -LocalAddress $LocalAddress `
    -RemoteAddress $RemoteAddress `
    -InterfaceType Wired `
    -Profile Private | Out-Null

[Environment]::SetEnvironmentVariable(
    "OLLAMA_HOST",
    ($LocalAddress + ":" + $Port),
    "User"
)

Write-Output "APPLIED: redemarrez Ollama pour appliquer OLLAMA_HOST."
