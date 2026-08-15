# _ollama_perso.ps1 — Script de persistance locale Ollama pour reconnection automatique
# Démarrage PC / ouverture session → vérifie Ollama, sauvegarde l'état, reprend la session

$ErrorActionPreference = "Stop"
$OLLAMA_HOST = $env:OLLAMA_HOST
if (-not $OLLAMA_HOST) {
    $OLLAMA_HOST = "http://localhost:11434"
}
$GAIA_SUPERVISOR = $PSScriptRoot
$PERSONAL_TRACKER = Join-Path $GAIA_SUPERVISOR "modules\personal_tracker.py"
$MEMORY_DIR = Join-Path (Join-Path $GAIA_SUPERVISOR "memory") "personal"

Write-Host "[Ollama Perso] Vérification de la connexion..." -ForegroundColor Yellow

# Vérifier que Python est disponible et exécuter le tracker
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    Write-Host "[Ollama Perso] Python non trouvé dans PATH - tentative venv..." -ForegroundColor Yellow
    $venvPython = Join-Path $GAIA_SUPERVISOR ".venv" "Scripts" "python.exe"
    if (Test-Path $venvPython) {
        $python = $venvPython
    } else {
        # Fallback vers le python du système ou le venv hermes
        $hermesVenv = "$env:LOCALAPPDATA\hermes\hermes-agent\venv\Scripts\python.exe"
        if (Test-Path $hermesVenv) {
            $python = $hermesVenv
        }
    }
}

if (-not $python) {
    Write-Host "[Ollama Perso] Python introuvable - annulation" -ForegroundColor Red
    exit 1
}

Write-Host "[Ollama Perso] Utilisation de: $($python.Version)" -ForegroundColor Green

# Exécuter le check Ollama
& $python "$PERSONAL_TRACKER" "check" | ConvertFrom-Json | ForEach-Object {
    Write-Host "[Ollama Perso] Status: $($_.status)" -ForegroundColor $(if ($_.status -eq "connected") {"Green"} else {"Red"})
    if ($_.status -eq "connected") {
        Write-Host "[Ollama Perso] Modèles disponibles: $($_.models_count)" -ForegroundColor Green
        $env:OLLAMA_STATUS = "connected"
        $env:OLLAMA_MODELS = $_.models -join ","
    } else {
        Write-Host "[Ollama Perso] Erreur: $($_.error)" -ForegroundColor Red
        $env:OLLAMA_STATUS = "disconnected"
        $env:OLLAMA_ERROR = $_.error
    }
}

# Sauvegarde de l'état de session
Write-Host "[Ollama Perso] Sauvegarde de l'état de session..." -ForegroundColor Yellow
$context = $env:CONTEXT_PREVIEW
$notes = "Session automatique - " + (Get-Date -Format "yyyy-MM-dd HH:mm")
& $python "$PERSONAL_TRACKER" "save" $context $notes | ConvertFrom-Json | ForEach-Object {
    Write-Host "[Ollama Perso] Session sauvegardée: $($_.saved_at)" -ForegroundColor Green
}

# Restauration si session existante
Write-Host "[Ollama Perso] Vérification session existante..." -ForegroundColor Yellow
$restore = & $python "$PERSONAL_TRACKER" "restore" | ConvertFrom-Json
if ($restore.status -eq "empty") {
    Write-Host "[Ollama Perso] Aucune session précédente - premier lancement" -ForegroundColor Cyan
} else {
    Write-Host "[Ollama Perso] Session précédente trouvée: $($restore.saved_at)" -ForegroundColor Green
    if ($restore.ollama_restored) {
        Write-Host "[Ollama Perso] Ollama accessible - session prête" -ForegroundColor Green
        $env:OLLAMA_SESSION_READY = "true"
    } else {
        Write-Host "[Ollama Perso] Ollama inaccessible au moment de la restauration" -ForegroundColor Yellow
    }
}

# Exposition des variables pour les scripts appelants
Write-Host "[Ollama Perso] Variables exposées:" -ForegroundColor Cyan
Write-Host "  OLLAMA_STATUS=$env:OLLAMA_STATUS"
Write-Host "  OLLAMA_SESSION_READY=$env:OLLAMA_SESSION_READY"
Write-Host "[Ollama Perso] Initialisation terminée" -ForegroundColor Green
