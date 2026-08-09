<#
.SYNOPSIS
    Build Gaia-Supervisor .exe one-file (PyInstaller) - M15
.DESCRIPTION
    Crée un exécutable autonome Windows (Gaia-Opal.exe) incluant :
    - gaia_opal.py (entry point UI principal)
    - modules/ + core/
    - config/runtime via gaia_common (aucun chemin D:\Gaia en dur)
    - Dépendances venv D:\Gaia\.venv
    Sortie: dist\Gaia-Opal.exe
.NOTES
    Lancer depuis PowerShell ADMIN (pour PyInstaller --onefile)
    Prérequis: pyinstaller installé dans D:\Gaia\.venv
#>

param(
    [switch]$Clean,
    [switch]$NoConsole
)

$ErrorActionPreference = 'Stop'

$RepoRoot = "C:\Users\sangoku\Documents\Gaia-Vault\03-Projects\Gaia-Supervisor"
$VenvPython = "D:\Gaia\.venv\Scripts\python.exe"
$VenvPyInstaller = "D:\Gaia\.venv\Scripts\pyinstaller.exe"
$DistDir = "$RepoRoot\dist"
$BuildDir = "$RepoRoot\build"
$SpecFile = "$RepoRoot\Gaia-Supervisor.spec"

if ($Clean) {
    Write-Host "🧹 Nettoyage build/dist..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force $DistDir -ErrorAction SilentlyContinue
    Remove-Item -Recurse -Force $BuildDir -ErrorAction SilentlyContinue
    Remove-Item -Force $SpecFile -ErrorAction SilentlyContinue
}

# Vérifications
if (-not (Test-Path $VenvPython)) {
    Write-Error "Venv Python introuvable: $VenvPython"
    exit 1
}
if (-not (Test-Path $VenvPyInstaller)) {
    Write-Host "Installation pyinstaller..." -ForegroundColor Cyan
    & $VenvPython -m pip install pyinstaller -q
}

# Génère le .spec si absent
if (-not (Test-Path $SpecFile)) {
    Write-Host "Génération .spec..." -ForegroundColor Cyan
    $SpecArgs = @(
        "--name=Gaia-Supervisor",
        "--distpath=$DistDir",
        "--workpath=$BuildDir",
        "--specpath=$RepoRoot",
        "--noconfirm",
        "--add-data=D:\Gaia\config;config",
        "--add-data=D:\Gaia\prompts;prompts",
        "--add-data=D:\Gaia\faces;faces",
        "--add-data=$RepoRoot\core;core",
        "--add-data=$RepoRoot\modules;modules",
        "--add-data=$RepoRoot\static;static",
        "--hidden-import=gaia_common",
        "--hidden-import=bootstrap",
        "--hidden-import=modules.agent_loop",
        "--hidden-import=modules.auto_eval",
        "--hidden-import=modules.backup",
        "--hidden-import=modules.profiles",
        "--hidden-import=modules.mcp_server",
        "--hidden-import=modules.mcp_client",
        "--hidden-import=core.memory_store",
        "--hidden-import=face_engine",
        "--hidden-import=voice_engine",
        "--hidden-import=daily_agent",
        "--hidden-import=memory_store",
        "--hidden-import=rag_docs",
        "--hidden-import=rag_judge",
        "--hidden-import=learning_log",
        "--hidden-import=image_rag",
        "--hidden-import=network_devices",
        "--hidden-import=devices",
        "--hidden-import=gaia_agents",
        "--hidden-import=gaia_3d",
        "--hidden-import=gaia_dreams",
        "--hidden-import=gaia_dreams_image",
        "--hidden-import=gaia_mesh",
        "--hidden-import=gaia_notify",
        "--hidden-import=gaia_offload",
        "--hidden-import=gaia_sim",
        "--hidden-import=github_search",
        "--hidden-import=oauth_qr",
        "--hidden-import=email_client",
        "--hidden-import=chat_history",
        "--hidden-import=security_utils",
        "--hidden-import=hardware_diag",
        "--hidden-import=health_dash",
        "--hidden-import=domotic",
        "--hidden-import=alerts",
        "--hidden-import=presence",
        "--hidden-import=usb_watch",
        "--hidden-import=smart_agenda",
        "--hidden-import=contextual_voice",
        "--hidden-import=archive_manager",
        "--hidden-import=face_consolidate",
        "--hidden-import=api_security",
        "--hidden-import=contextual_voice",
        "--hidden-import=future_stubs",
        "--hidden-import=skills",
        "--collect-all=cv2",
        "--collect-all=numpy",
        "--collect-all=requests",
        "--collect-all=fastapi",
        "--collect-all=uvicorn",
        "--collect-all=ultralytics",
        "--collect-all=onnxruntime",
        "--collect-all=PIL",
    )
    if ($NoConsole) { $SpecArgs += "--noconsole" }
    
    & $VenvPyInstaller @SpecArgs "$RepoRoot\supervisor.py"
}

# Build final
Write-Host "Build .exe..." -ForegroundColor Cyan
& $VenvPyInstaller "$SpecFile" --clean --noconfirm

# Vérification
$Exe = "$DistDir\Gaia-Supervisor.exe"
if (Test-Path $Exe) {
    $Size = [math]::Round((Get-Item $Exe).Length / 1MB, 1)
    Write-Host "✅ Build OK: $Exe ($Size MB)" -ForegroundColor Green
    
    # Copie sur clé USB si montée
    $UsbDest = "F:\gaia\bin\Gaia-Supervisor.exe"
    if (Test-Path "F:\gaia") {
        Write-Host "Copie vers clé USB..." -ForegroundColor Cyan
        Copy-Item -Force $Exe -Destination $UsbDest
        Write-Host "✅ Clé USB mise à jour: $UsbDest" -ForegroundColor Green
    }
} else {
    Write-Error "Build échoué: .exe non généré"
    exit 1
}