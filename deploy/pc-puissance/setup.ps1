# ═══════════════════════════════════════════════════════════════════════════════
# Gaia-Opal — Script de configuration automatique pour le PC-Puissance (Windows 11)
# ═══════════════════════════════════════════════════════════════════════════════
#
# Ce script configure automatiquement le PC-Puissance à partir des informations
# stockées dans le dépôt GitHub Gaia-Opal.
#
# Usage :
#   Exécuter en tant qu'administrateur dans PowerShell :
#   Invoke-WebRequest -Uri "https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/main/deploy/pc-puissance/setup.ps1" -OutFile "$env:TEMP\setup.ps1"; powershell -ExecutionPolicy Bypass -File "$env:TEMP\setup.ps1"
#
# Prérequis :
#   - Windows 11 Pro
#   - Connexion internet
#   - Droits administrateur
#
# ═══════════════════════════════════════════════════════════════════════════════

# Vérifier les droits administrateur
if (-NOT ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")) {
    Write-Warning "Ce script doit être exécuté en tant qu'administrateur."
    Write-Warning "Cliquez droit sur PowerShell et sélectionnez 'Exécuter en tant qu'administrateur'."
    pause
    exit 1
}

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

$REPO_URL = "https://github.com/Eliian3009/Gaia-Supervisor.git"
$INSTALL_DIR = "C:\Gaia-Supervisor"
$PC_PUISSANCE_IP = "10.0.0.1"
$MINI_PC_IP = "10.0.0.2"
$TABLETTE_IP = "10.0.0.10"
$GAIA_OPAL_PORT = 8080
$OLLAMA_PORT = 11434

# ═══════════════════════════════════════════════════════════════════════════════
# FONCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

function Write-Info { param($msg) Write-Host "[INFO] $msg" -ForegroundColor Cyan }
function Write-Success { param($msg) Write-Host "[OK] $msg" -ForegroundColor Green }
function Write-Warn { param($msg) Write-Host "[WARN] $msg" -ForegroundColor Yellow }
function Write-Error { param($msg) Write-Host "[ERROR] $msg" -ForegroundColor Red }

# ═══════════════════════════════════════════════════════════════════════════════
# VÉRIFICATIONS PRÉLIMINAIRES
# ═══════════════════════════════════════════════════════════════════════════════

Write-Host ""
Write-Host "═══════════════════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  🖥️  Gaia-Opal — Configuration automatique PC-Puissance" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# Vérifier Windows 11
$os = Get-CimInstance Win32_OperatingSystem
if ($os.Caption -notlike "*Windows 11*") {
    Write-Warn "Ce script est conçu pour Windows 11."
    Write-Warn "Détecté: $($os.Caption)"
    $continue = Read-Host "Continuer quand même ? (o/N)"
    if ($continue -ne "o") { exit 1 }
}
Write-Success "Windows 11 détecté"

# Vérifier la connexion internet
if (-not (Test-NetConnection -ComputerName github.com -Port 443 -InformationLevel Quiet)) {
    Write-Error "Pas de connexion internet (github.com inaccessible)"
    pause
    exit 1
}
Write-Success "Connexion internet OK"

# ═══════════════════════════════════════════════════════════════════════════════
# INSTALLATION DES DÉPENDANCES
# ═══════════════════════════════════════════════════════════════════════════════

Write-Info "Installation des dépendances..."

# Installer Chocolatei si absent
if (-not (Get-Command choco -ErrorAction SilentlyContinue)) {
    Write-Info "Installation de Chocolatey..."
    Set-ExecutionPolicy Bypass -Scope Process -Force
    [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
    iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
}

# Installer Git
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Info "Installation de Git..."
    choco install git -y
}

# Installer Python
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Info "Installation de Python..."
    choco install python -y
}

# Installer Ollama
if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    Write-Info "Installation d'Ollama..."
    choco install ollama -y
}

Write-Success "Dépendances installées"

# ═══════════════════════════════════════════════════════════════════════════════
# CLONAGE DU DÉPÔT
# ═══════════════════════════════════════════════════════════════════════════════

Write-Info "Clonage du dépôt GitHub..."

if (Test-Path $INSTALL_DIR) {
    Write-Warn "Le dossier $INSTALL_DIR existe déjà"
    Set-Location $INSTALL_DIR
    git pull origin main
} else {
    git clone $REPO_URL $INSTALL_DIR
    Set-Location $INSTALL_DIR
}

Write-Success "Dépôt cloné dans $INSTALL_DIR"

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION PYTHON
# ═══════════════════════════════════════════════════════════════════════════════

Write-Info "Configuration de l'environnement Python..."

# Créer un venv
python -m venv .venv

# Activer le venv
& .\.venv\Scripts\Activate.ps1

# Installer les dépendances
pip install --upgrade pip
pip install -r requirements.txt

Write-Success "Environnement Python configuré"

# ═══════════════════════════════════════════════════════════════════════════════
# CRÉATION DU FICHIER DE CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

Write-Info "Création de la configuration..."

$config = @{
    device = "pc-puissance"
    role = "compute"
    ip = $PC_PUISSANCE_IP
    hostname = $env:COMPUTERNAME
    ports = @{
        gaia_opal = $GAIA_OPAL_PORT
        ollama = $OLLAMA_PORT
    }
    network = @{
        pc_puissance = $PC_PUISSANCE_IP
        mini_pc = $MINI_PC_IP
        tablette = $TABLETTE_IP
        iphone = "10.0.0.11"
    }
    ollama = @{
        url = "http://localhost:$OLLAMA_PORT"
        chat_model = "qwen3:14b"
        embedding_model = "nomic-embed-text:latest"
    }
    backend = @{
        mini_pc_url = "http://$MINI_PC_IP:8080"
        rag_server_url = "http://$MINI_PC_IP:8000"
    }
} | ConvertTo-Json -Depth 3

$config | Out-File -FilePath "$INSTALL_DIR\config\gaia.pc-puissance.json" -Encoding UTF8

Write-Success "Configuration créée : $INSTALL_DIR\config\gaia.pc-puissance.json"

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION DU FIREWALL
# ═══════════════════════════════════════════════════════════════════════════════

Write-Info "Configuration du firewall..."

# Ouvrir les ports
New-NetFirewallRule -DisplayName "Gaia-Opal" -Direction Inbound -LocalPort $GAIA_OPAL_PORT -Protocol TCP -Action Allow -ErrorAction SilentlyContinue
New-NetFirewallRule -DisplayName "Ollama" -Direction Inbound -LocalPort $OLLAMA_PORT -Protocol TCP -Action Allow -ErrorAction SilentlyContinue

Write-Success "Firewall configuré"

# ═══════════════════════════════════════════════════════════════════════════════
# CRÉATION DU RACCOURCI BUREAU
# ═══════════════════════════════════════════════════════════════════════════════

Write-Info "Création du raccourci sur le bureau..."

$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("$env:USERPROFILE\Desktop\Gaia-Opal.lnk")
$Shortcut.TargetPath = "$INSTALL_DIR\.venv\Scripts\python.exe"
$Shortcut.Arguments = "gaia_opal_run.py"
$Shortcut.WorkingDirectory = $INSTALL_DIR
$Shortcut.Description = "Gaia-Opal — Compagnon IA local"
$Shortcut.Save()

Write-Success "Raccourci créé sur le bureau"

# ═══════════════════════════════════════════════════════════════════════════════
# DÉMARRAGE D'OLLAMA
# ═══════════════════════════════════════════════════════════════════════════════

Write-Info "Démarrage d'Ollama..."

Start-Process -FilePath "ollama" -ArgumentList "serve" -WindowStyle Hidden

Start-Sleep -Seconds 3

# Vérifier Ollama
try {
    $response = Invoke-RestMethod -Uri "http://localhost:$OLLAMA_PORT/api/tags" -Method GET -TimeoutSec 5
    Write-Success "Ollama démarré"
} catch {
    Write-Warn "Ollama en cours de démarrage..."
}

# ═══════════════════════════════════════════════════════════════════════════════
# RÉSUMÉ
# ═══════════════════════════════════════════════════════════════════════════════

Write-Host ""
Write-Host "═══════════════════════════════════════════════════════════════════════════════" -ForegroundColor Green
Write-Host "  ✅ Configuration terminée !" -ForegroundColor Green
Write-Host "═══════════════════════════════════════════════════════════════════════════════" -ForegroundColor Green
Write-Host ""
Write-Host "  📁 Installation :     $INSTALL_DIR"
Write-Host "  🐍 Python venv :      $INSTALL_DIR\.venv"
Write-Host "  🌐 Gaia-Opal :        http://localhost:$GAIA_OPAL_PORT"
Write-Host "  🤖 Ollama :           http://localhost:$OLLAMA_PORT"
Write-Host ""
Write-Host "  📋 Commandes utiles :"
Write-Host "    cd $INSTALL_DIR"
Write-Host "    .venv\Scripts\python.exe gaia_opal_run.py"
Write-Host ""
Write-Host "  🌐 Depuis le Mini-PC ($MINI_PC_IP) :"
Write-Host "    curl http://$PC_PUISSANCE_IP`:$GAIA_OPAL_PORT/health"
Write-Host ""
Write-Host "═══════════════════════════════════════════════════════════════════════════════" -ForegroundColor Green
Write-Host ""

pause
