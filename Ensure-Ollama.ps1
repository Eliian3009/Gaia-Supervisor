<#
.SYNOPSIS
  Ensure-Ollama.ps1 — Démarre / vérifie Ollama pour Gaia-Opal (supprime le lag ~1s SIM).

.DESCRIPTION
  Le micro-benchmark montre ~1000 ms sur omniroute / agent_loop.tick quand
  Ollama n'écoute pas sur :11434 (attente TCP puis fallback SIM).

  Ce script :
    1) teste http://127.0.0.1:11434/api/tags (ou -BaseUrl mesh)
    2) lance `ollama serve` si besoin
    3) attend jusqu'à Ready (poll court)
    4) optionnel : pull + warm du modèle chat Gaia

.EXAMPLE
  # Sur le PC Puissance (Ollama local)
  powershell -NoProfile -ExecutionPolicy Bypass -File .\Ensure-Ollama.ps1 -Warm

.EXAMPLE
  # Mini-PC : pointer vers le PC Puissance via RJ45
  powershell -NoProfile -ExecutionPolicy Bypass -File .\Ensure-Ollama.ps1 -BaseUrl http://10.0.0.1:11434 -NoStart

.EXAMPLE
  # Puis lancer Opal
  .\Ensure-Ollama.ps1 -Warm ; .\Lancer-GaiaOpal.bat
#>
[CmdletBinding()]
param(
    [string]$BaseUrl = "http://127.0.0.1:11434",
    [string]$Model = "nemotron-nano:9b",
    [string[]]$AltModels = @("qwen2.5:3b"),
    [int]$TimeoutSec = 45,
    [switch]$Warm,
    [switch]$PullIfMissing,
    [switch]$NoStart,
    [switch]$Quiet
)

$ErrorActionPreference = "Continue"
$ProgressPreference = "SilentlyContinue"

function Write-Info([string]$msg) {
    if (-not $Quiet) { Write-Host "[Ollama] $msg" -ForegroundColor Cyan }
}
function Write-Ok([string]$msg) {
    if (-not $Quiet) { Write-Host "[Ollama] OK  $msg" -ForegroundColor Green }
}
function Write-Warn([string]$msg) {
    Write-Host "[Ollama] WARN $msg" -ForegroundColor Yellow
}
function Write-Err([string]$msg) {
    Write-Host "[Ollama] ERR  $msg" -ForegroundColor Red
}

function Test-OllamaReady([string]$url) {
    try {
        $r = Invoke-WebRequest -Uri ($url.TrimEnd("/") + "/api/tags") -UseBasicParsing -TimeoutSec 2
        return ($r.StatusCode -eq 200)
    } catch {
        return $false
    }
}

function Find-OllamaExe {
    $candidates = @(
        "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe",
        "$env:ProgramFiles\Ollama\ollama.exe",
        "${env:ProgramFiles(x86)}\Ollama\ollama.exe"
    )
    foreach ($c in $candidates) {
        if (Test-Path -LiteralPath $c) { return $c }
    }
    $cmd = Get-Command ollama -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    return $null
}

function Start-OllamaServe {
    $exe = Find-OllamaExe
    if (-not $exe) {
        Write-Err "ollama.exe introuvable. Installe https://ollama.com/download puis relance."
        return $false
    }
    Write-Info "Démarrage: $exe serve"
    # Serve détaché (fenêtre minimisée) — l'app Ollama Desktop peut aussi déjà tourner
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $exe
    $psi.Arguments = "serve"
    $psi.UseShellExecute = $true
    $psi.WindowStyle = [System.Diagnostics.ProcessWindowStyle]::Minimized
    try {
        [void][System.Diagnostics.Process]::Start($psi)
    } catch {
        Write-Warn ("Start serve: " + $_.Exception.Message)
        # Essai via Start-Process
        try {
            Start-Process -FilePath $exe -ArgumentList "serve" -WindowStyle Minimized | Out-Null
        } catch {
            Write-Err ("Impossible de démarrer ollama serve: " + $_.Exception.Message)
            return $false
        }
    }
    return $true
}

function Get-OllamaTags([string]$url) {
    try {
        $r = Invoke-RestMethod -Uri ($url.TrimEnd("/") + "/api/tags") -TimeoutSec 5
        return @($r.models | ForEach-Object { $_.name })
    } catch {
        return @()
    }
}

function Ensure-Model([string]$exe, [string]$name) {
    Write-Info "Pull modèle: $name"
    & $exe pull $name
    return ($LASTEXITCODE -eq 0)
}

function Warm-Model([string]$url, [string]$name) {
    Write-Info "Warm-up: $name (1 token)"
    $body = @{
        model  = $name
        stream = $false
        prompt = "ok"
        options = @{ num_predict = 1 }
    } | ConvertTo-Json -Depth 4
    try {
        $null = Invoke-RestMethod -Uri ($url.TrimEnd("/") + "/api/generate") `
            -Method Post -Body $body -ContentType "application/json" -TimeoutSec 180
        Write-Ok "modèle chaud: $name"
        return $true
    } catch {
        Write-Warn ("warm échoué: " + $_.Exception.Message)
        return $false
    }
}

# --- main ---
Write-Info "BaseUrl=$BaseUrl  Model=$Model  Timeout=${TimeoutSec}s"
$isLocal = $BaseUrl -match "127\.0\.0\.1|localhost"

if (Test-OllamaReady $BaseUrl) {
    Write-Ok "déjà prêt sur $BaseUrl"
} else {
    if ($NoStart -or -not $isLocal) {
        Write-Err "Ollama non joignable sur $BaseUrl (NoStart ou URL distante)."
        if (-not $isLocal) {
            Write-Warn "Sur Mini-PC: lance Ensure-Ollama.ps1 -Warm sur le PC Puissance (10.0.0.1),"
            Write-Warn "ou démarre Ollama Desktop là-bas, puis reteste ce script avec -BaseUrl http://10.0.0.1:11434 -NoStart"
        }
        exit 2
    }
    # Process déjà là ?
    $proc = Get-Process -Name "ollama","Ollama" -ErrorAction SilentlyContinue
    if (-not $proc) {
        if (-not (Start-OllamaServe)) { exit 3 }
    } else {
        Write-Info "process Ollama présent, attente API…"
    }
    $deadline = (Get-Date).AddSeconds($TimeoutSec)
    $ready = $false
    while ((Get-Date) -lt $deadline) {
        if (Test-OllamaReady $BaseUrl) { $ready = $true; break }
        Start-Sleep -Milliseconds 400
    }
    if (-not $ready) {
        Write-Err "API toujours down après ${TimeoutSec}s: $BaseUrl"
        Write-Warn "Ouvre Ollama Desktop manuellement, ou: ollama serve"
        exit 4
    }
    Write-Ok "API prête"
}

$tags = Get-OllamaTags $BaseUrl
Write-Info ("modèles: " + ($(if ($tags) { $tags -join ", " } else { "(aucun)" })))

$exe = Find-OllamaExe
$need = @($Model) + $AltModels
$have = $false
foreach ($m in $need) {
    $hit = $tags | Where-Object { $_ -eq $m -or $_ -like "$m*" }
    if ($hit) { $have = $true; $Model = ($hit | Select-Object -First 1); break }
}

if (-not $have) {
    if ($PullIfMissing -or $Warm) {
        if (-not $exe) {
            Write-Warn "Pull impossible (ollama.exe local absent) — modèle distant?"
        } elseif (-not $isLocal) {
            Write-Warn "Pull distant non supporté ici — pull sur le nœud Ollama."
        } else {
            if (-not (Ensure-Model $exe $Model)) {
                Write-Warn "Pull $Model échoué — tente $($AltModels[0])"
                if ($AltModels.Count -gt 0) {
                    $Model = $AltModels[0]
                    [void](Ensure-Model $exe $Model)
                }
            }
        }
    } else {
        Write-Warn "Modèle '$Model' absent. Relance avec -PullIfMissing ou -Warm."
    }
}

if ($Warm) {
    [void](Warm-Model $BaseUrl $Model)
}

# Env utiles pour la session courante (et enfants si dot-sourcé)
$env:OLLAMA_HOST = ($BaseUrl -replace '^https?://', '')
# Indique à Gaia d'utiliser cette base (lu si tu ajoutes cfg via env plus tard)
$env:GAIA_OLLAMA_BASE = $BaseUrl

Write-Ok "prêt — lag SIM ~1s évité si Gaia pointe sur $BaseUrl"
Write-Host ""
Write-Host "  Ensuite:  .\Lancer-GaiaOpal.bat" -ForegroundColor White
Write-Host "  Ou Mini-PC mesh:  .\Ensure-Ollama.ps1 -BaseUrl http://10.0.0.1:11434 -NoStart -Warm" -ForegroundColor DarkGray
exit 0
