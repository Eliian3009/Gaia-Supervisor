<#
.SYNOPSIS
    Bootstrap idempotent de Gaia-Opal sur le Mini-PC (tete 24/7, RJ45 10.0.0.2).

.DESCRIPTION
    Prepare un clone Gaia-Opal-Work sur le Mini-PC pour qu'il delegue l'inference
    au PC Puissance (10.0.0.1:11434) via Ollama. Idempotent : re-lancable sans
    effet de bord. 100% offline (hors clone git initial si non present).

    - Copie config/gaia.minipc.json -> gaia.json (pointe Ollama -> 10.0.0.1)
    - Copie config/.env.gaia-real.minipc.example -> .env
    - Installe les dependances Python du venv local (requirements si present)
    - Valide : Ollama remote joignable + import Gaia-Opal OK

.PARAMETER RepoPath
    Chemin du clone Gaia-Opal-Work sur le Mini-PC (defaut: D:\Gaia\Gaia-Opal-Work).

.PARAMETER SkipDeps
    Si present, n'installe pas les dependances (deja fait / offline strict).

.EXAMPLE
    .\bootstrap_minipc.ps1
    .\bootstrap_minipc.ps1 -RepoPath 'E:\Gaia-Opal-Work' -SkipDeps
#>
[CmdletBinding()]
param(
    [string]$RepoPath = 'D:\Gaia\Gaia-Opal-Work',
    [switch]$SkipDeps
)

$ErrorActionPreference = 'Stop'
$PC_PUISSANCE = '10.0.0.1'
$OLLAMA_PORT  = 11434

function Write-Step($msg) { Write-Host ('[bootstrap] ' + $msg) -ForegroundColor Cyan }

Write-Step ('Cible: ' + $RepoPath + ' (Mini-PC tete, delegue a ' + $PC_PUISSANCE + ':' + $OLLAMA_PORT + ')')

# 1) Repo present ?
if (-not (Test-Path $RepoPath)) {
    Write-Step ('ERREUR: clone absent sur ' + $RepoPath + '. Clone d''abord Gaia-Opal-Work via git.')
    exit 1
}
if (-not (Test-Path (Join-Path $RepoPath 'core'))) {
    Write-Step ('ERREUR: ' + $RepoPath + ' ne ressemble pas a un repo Gaia-Opal (core/ manquant).')
    exit 1
}
Write-Step 'Repo detecte OK'

# 2) Config Mini-PC -> gaia.json
$srcCfg = Join-Path $RepoPath 'config\gaia.minipc.json'
$dstCfg = Join-Path $RepoPath 'gaia.json'
if (Test-Path $srcCfg) {
    Copy-Item $srcCfg $dstCfg -Force
    Write-Step ('gaia.json <- config/gaia.minipc.json (Ollama -> ' + $PC_PUISSANCE + ':' + $OLLAMA_PORT + ')')
} else {
    Write-Step 'WARN: config/gaia.minipc.json introuvable, gaia.json non ecrase'
}

# 3) .env Mini-PC
$srcEnv = Join-Path $RepoPath 'config\.env.gaia-real.minipc.example'
$dstEnv = Join-Path $RepoPath '.env'
if (Test-Path $srcEnv) {
    Copy-Item $srcEnv $dstEnv -Force
    Write-Step '.env <- config/.env.gaia-real.minipc.example'
}

# 4) Dependances (venv local si present, sinon python global)
if (-not $SkipDeps) {
    $venv = Join-Path $RepoPath '.venv'
    $py = if (Test-Path $venv) { Join-Path $venv 'Scripts\python.exe' } else { 'python' }
    $req = Join-Path $RepoPath 'requirements.txt'
    if (Test-Path $req) {
        Write-Step ('Installation dependances via ' + $py + ' -m pip install -r ' + $req)
        & $py -m pip install -r $req 2>&1 | Select-Object -Last 3
    } else {
        Write-Step 'WARN: aucun requirements.txt trouve, dependances non installees'
    }
} else {
    Write-Step 'SkipDeps: dependances non installees (option)'
}

# 5) Validation Ollama remote
Write-Step ('Test Ollama remote (' + $PC_PUISSANCE + ':' + $OLLAMA_PORT + ')...')
try {
    $r = Invoke-RestMethod -Uri ('http://' + $PC_PUISSANCE + ':' + $OLLAMA_PORT + '/api/tags') -TimeoutSec 5
    $n = ($r.models | Measure-Object).Count
    Write-Step ('Ollama UP — ' + $n + ' modeles joignables depuis le Mini-PC')
} catch {
    Write-Step ('WARN: Ollama remote injoignable (' + $_.Exception.Message + '). Verifie RJ45 + PC Puissance allume.')
}

# 6) Import Gaia-Opal
Write-Step 'Validation import Gaia-Opal...'
Push-Location $RepoPath
try {
    $py = if (Test-Path (Join-Path $RepoPath '.venv')) { '.\.venv\Scripts\python.exe' } else { 'python' }
    & $py -c 'import bootstrap; import gaia_common as gc; print(''  Gaia-Opal import OK — base '', gc.GAIA_BASE)' 2>&1 | Select-Object -Last 2
    Write-Step 'Import OK'
} catch {
    Write-Step ('WARN: import Gaia-Opal a echoue: ' + $_.Exception.Message)
} finally {
    Pop-Location
}

Write-Step 'Bootstrap Mini-PC termine (idempotent). Prochain: python os.py native sur le Mini-PC.'
