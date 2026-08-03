<#
.SYNOPSIS
  Ensure-Ollama.ps1 — Démarre / vérifie Ollama local sur CE PC (Gaia-Opal).

.DESCRIPTION
  Tout tourne ici : http://127.0.0.1:11434
  Corrige le lag ~1s (omniroute / agent_loop) quand Ollama est éteint
  (attente TCP puis fallback SIM).

  1) teste l'API locale
  2) lance `ollama serve` si besoin
  3) attend Ready
  4) optionnel : pull + warm du modèle chat

.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File .\Ensure-Ollama.ps1 -Warm -PullIfMissing

.EXAMPLE
  .\Lancer-GaiaOpal-Avec-Ollama.bat
#>
[CmdletBinding()]
param(
    [string]$Model = "nemotron-nano:9b",
    [string[]]$AltModels = @("qwen2.5:3b"),
    [int]$TimeoutSec = 45,
    [switch]$Warm,
    [switch]$PullIfMissing,
    [switch]$Quiet
)

$ErrorActionPreference = "Continue"
$ProgressPreference = "SilentlyContinue"
$BaseUrl = "http://127.0.0.1:11434"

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

function Test-OllamaReady {
    try {
        $r = Invoke-WebRequest -Uri ($BaseUrl + "/api/tags") -UseBasicParsing -TimeoutSec 2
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
    Write-Info "Démarrage local: $exe serve"
    try {
        Start-Process -FilePath $exe -ArgumentList "serve" -WindowStyle Minimized | Out-Null
    } catch {
        Write-Err ("Impossible de démarrer ollama serve: " + $_.Exception.Message)
        return $false
    }
    return $true
}

function Get-OllamaTags {
    try {
        $r = Invoke-RestMethod -Uri ($BaseUrl + "/api/tags") -TimeoutSec 5
        return @($r.models | ForEach-Object { $_.name })
    } catch {
        return @()
    }
}

function Ensure-Model([string]$exe, [string]$name) {
    Write-Info "Pull modèle local: $name"
    & $exe pull $name
    return ($LASTEXITCODE -eq 0)
}

function Warm-Model([string]$name) {
    Write-Info "Warm-up local: $name (1 token)"
    $body = @{
        model   = $name
        stream  = $false
        prompt  = "ok"
        options = @{ num_predict = 1 }
    } | ConvertTo-Json -Depth 4
    try {
        $null = Invoke-RestMethod -Uri ($BaseUrl + "/api/generate") `
            -Method Post -Body $body -ContentType "application/json" -TimeoutSec 180
        Write-Ok "modèle chaud: $name"
        return $true
    } catch {
        Write-Warn ("warm échoué: " + $_.Exception.Message)
        return $false
    }
}

# --- main (PC local only) ---
Write-Info "PC local $BaseUrl | Model=$Model | Timeout=${TimeoutSec}s"

if (Test-OllamaReady) {
    Write-Ok "déjà prêt"
} else {
    $proc = Get-Process -Name "ollama","Ollama" -ErrorAction SilentlyContinue
    if (-not $proc) {
        if (-not (Start-OllamaServe)) { exit 3 }
    } else {
        Write-Info "process Ollama présent, attente API…"
    }
    $deadline = (Get-Date).AddSeconds($TimeoutSec)
    $ready = $false
    while ((Get-Date) -lt $deadline) {
        if (Test-OllamaReady) { $ready = $true; break }
        Start-Sleep -Milliseconds 400
    }
    if (-not $ready) {
        Write-Err "API toujours down après ${TimeoutSec}s sur $BaseUrl"
        Write-Warn "Ouvre Ollama Desktop, ou dans un terminal: ollama serve"
        exit 4
    }
    Write-Ok "API prête"
}

$tags = Get-OllamaTags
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
            Write-Warn "Pull impossible — ollama.exe absent du PATH."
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
    [void](Warm-Model $Model)
}

$env:OLLAMA_HOST = "127.0.0.1:11434"
$env:GAIA_OLLAMA_BASE = $BaseUrl

Write-Ok "prêt sur ce PC — lag SIM ~1s évité"
Write-Host ""
Write-Host "  Ensuite:  .\Lancer-GaiaOpal.bat" -ForegroundColor White
Write-Host "  Ou tout-en-un:  .\Lancer-GaiaOpal-Avec-Ollama.bat" -ForegroundColor DarkGray
exit 0
