<#
.SYNOPSIS
  Setup-Gaia.ps1 — Installateur complet Ga-ia / Gaia-Opal (Windows).

.DESCRIPTION
  Installe et configure tous les prérequis pour faire tourner Ga-ia n'importe où :
    - Python 3.11 + venv + pip (mode développeur / sources)
    - Ollama (LLM local) + modèles chat
    - FFmpeg portable (vision / caméra)
    - Arborescence GAIA_BASE + config/gaia.json
    - Raccourcis Bureau et menu Démarrer

.PARAMETER Mode
  Full       — installation complète depuis les sources (développeur)
  PostInstall — après MSI Inno Setup (EXE PyInstaller déjà présent)
  PrereqsOnly — uniquement Ollama + FFmpeg + GAIA_BASE
  Dev        — alias de Full

.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File .\installer\Setup-Gaia.ps1

.EXAMPLE
  .\installer\Setup-Gaia.ps1 -Mode PostInstall -GaiaBase "$env:USERPROFILE\Gaia"
#>
[CmdletBinding()]
param(
    [ValidateSet("Full", "PostInstall", "PrereqsOnly", "Dev")]
    [string]$Mode = "Full",
    [string]$GaiaBase = "",
    [string]$RepoRoot = "",
    [switch]$SkipPython,
    [switch]$SkipOllama,
    [switch]$SkipFFmpeg,
    [switch]$SkipModels,
    [switch]$SkipShortcut,
    [switch]$Quiet
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

# ── Chemins ──────────────────────────────────────────────────────────────────

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $RepoRoot) {
    $RepoRoot = (Resolve-Path (Join-Path $ScriptDir "..")).Path
}
if (-not $GaiaBase) {
    $GaiaBase = Join-Path $env:USERPROFILE "Gaia"
}

$VersionFile = Join-Path $RepoRoot "VERSION"
$GaiaVersion = "1.2.0-opal"
if (Test-Path $VersionFile) {
    $GaiaVersion = (Get-Content $VersionFile -Raw).Trim()
}
$GaiaExeName = "Gaia-Opal-$GaiaVersion.exe"
$GaiaBase = [System.IO.Path]::GetFullPath($GaiaBase)
$ManifestPath = Join-Path $ScriptDir "prerequisites.json"
$ConfigTemplate = Join-Path $ScriptDir "config\gaia.json.template"
$Requirements = Join-Path $RepoRoot "requirements.txt"
$VenvDir = Join-Path $GaiaBase ".venv"
$VenvPython = Join-Path $VenvDir "Scripts\python.exe"
$VenvPip = Join-Path $VenvDir "Scripts\pip.exe"
$LogFile = Join-Path $GaiaBase "logs\install-$(Get-Date -Format 'yyyyMMdd-HHmmss').log"

$Manifest = @{}
if (Test-Path $ManifestPath) {
    $Manifest = Get-Content $ManifestPath -Raw | ConvertFrom-Json
}

$IsPostInstall = ($Mode -eq "PostInstall")
$NeedsPython = (-not $SkipPython) -and ($Mode -in @("Full", "Dev"))

# ── Helpers ──────────────────────────────────────────────────────────────────

function Write-Step([string]$msg) {
    if (-not $Quiet) { Write-Host "`n[Ga-ia] $msg" -ForegroundColor Cyan }
    Add-Content -Path $LogFile -Value "[$(Get-Date -Format 'HH:mm:ss')] $msg" -ErrorAction SilentlyContinue
}
function Write-Ok([string]$msg) {
    if (-not $Quiet) { Write-Host "[Ga-ia] OK  $msg" -ForegroundColor Green }
    Add-Content -Path $LogFile -Value "[OK] $msg" -ErrorAction SilentlyContinue
}
function Write-Warn([string]$msg) {
    Write-Host "[Ga-ia] WARN $msg" -ForegroundColor Yellow
    Add-Content -Path $LogFile -Value "[WARN] $msg" -ErrorAction SilentlyContinue
}
function Write-Err([string]$msg) {
    Write-Host "[Ga-ia] ERR  $msg" -ForegroundColor Red
    Add-Content -Path $LogFile -Value "[ERR] $msg" -ErrorAction SilentlyContinue
}

function Test-Command([string]$name) {
    return [bool](Get-Command $name -ErrorAction SilentlyContinue)
}

function Get-WingetPath {
    $cmd = Get-Command winget -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    $candidate = "$env:LOCALAPPDATA\Microsoft\WindowsApps\winget.exe"
    if (Test-Path $candidate) { return $candidate }
    return $null
}

function Install-WithWinget([string]$id, [string]$label) {
    $winget = Get-WingetPath
    if (-not $winget) {
        Write-Warn "winget absent — installe $label manuellement : $id"
        return $false
    }
    Write-Step "Installation $label via winget ($id)…"
    & $winget install --id $id --accept-package-agreements --accept-source-agreements --silent
    if ($LASTEXITCODE -eq 0 -or $LASTEXITCODE -eq -1978335189) {
        Write-Ok "$label installé"
        return $true
    }
    Write-Warn "winget $id → code $LASTEXITCODE"
    return $false
}

function Find-Python311 {
    $candidates = @(
        "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe",
        "$env:ProgramFiles\Python311\python.exe",
        (Join-Path $RepoRoot ".venv\Scripts\python.exe"),
        (Join-Path $GaiaBase ".venv\Scripts\python.exe")
    )
    foreach ($c in $candidates) {
        if (Test-Path $c) {
            $ver = & $c --version 2>&1
            if ($ver -match "3\.11") { return $c }
        }
    }
    $sys = Get-Command python -ErrorAction SilentlyContinue
    if ($sys) {
        $ver = & $sys.Source --version 2>&1
        if ($ver -match "3\.11") { return $sys.Source }
    }
    return $null
}

function Install-Python311 {
    if (Find-Python311) {
        Write-Ok "Python 3.11 déjà présent"
        return $true
    }
    Write-Step "Python 3.11 requis…"
    if (Install-WithWinget "Python.Python.3.11" "Python 3.11") {
        Start-Sleep -Seconds 3
        $env:Path = [System.Environment]::GetEnvironmentVariable("Path", "Machine") + ";" +
                    [System.Environment]::GetEnvironmentVariable("Path", "User")
        return [bool](Find-Python311)
    }
    Write-Warn "Télécharge Python 3.11 : https://www.python.org/downloads/release/python-3119/"
    Write-Warn "Coche « Add python.exe to PATH » lors de l'installation."
    return $false
}

function Initialize-Venv {
    $py = Find-Python311
    if (-not $py) {
        Write-Err "Python 3.11 introuvable"
        return $false
    }
    if (-not (Test-Path $VenvPython)) {
        Write-Step "Création venv : $VenvDir"
        & $py -m venv $VenvDir
        if ($LASTEXITCODE -ne 0) { return $false }
    }
    Write-Step "Installation dépendances pip…"
    & $VenvPython -m pip install --upgrade pip wheel -q
    if (Test-Path $Requirements) {
        & $VenvPython -m pip install -r $Requirements -q
    } else {
        & $VenvPython -m pip install "PyQt6>=6.6" "requests>=2.31" "numpy>=1.26,<2" -q
    }
    if ($LASTEXITCODE -ne 0) {
        Write-Err "pip install échoué"
        return $false
    }
    Write-Ok "venv prêt : $VenvDir"
    return $true
}

function Find-OllamaExe {
    $candidates = @(
        "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe",
        "$env:ProgramFiles\Ollama\ollama.exe",
        "${env:ProgramFiles(x86)}\Ollama\ollama.exe"
    )
    foreach ($c in $candidates) {
        if (Test-Path $c) { return $c }
    }
    $cmd = Get-Command ollama -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    return $null
}

function Test-OllamaReady {
    try {
        $r = Invoke-WebRequest -Uri "http://127.0.0.1:11434/api/tags" -UseBasicParsing -TimeoutSec 3
        return ($r.StatusCode -eq 200)
    } catch { return $false }
}

function Install-Ollama {
    if (Find-OllamaExe) {
        Write-Ok "Ollama déjà installé"
        return $true
    }
    Write-Step "Installation Ollama (LLM local)…"
    if (Install-WithWinget "Ollama.Ollama" "Ollama") {
        Start-Sleep -Seconds 5
        return [bool](Find-OllamaExe)
    }
    $url = "https://ollama.com/download/OllamaSetup.exe"
    $tmp = Join-Path $env:TEMP "OllamaSetup.exe"
    Write-Step "Téléchargement Ollama…"
    try {
        Invoke-WebRequest -Uri $url -OutFile $tmp -UseBasicParsing
        Start-Process -FilePath $tmp -ArgumentList "/S" -Wait
        Start-Sleep -Seconds 3
        return [bool](Find-OllamaExe)
    } catch {
        Write-Warn "Téléchargement Ollama échoué : $($_.Exception.Message)"
        return $false
    }
}

function Start-OllamaIfNeeded {
    if (Test-OllamaReady) { return $true }
    $exe = Find-OllamaExe
    if (-not $exe) { return $false }
    Write-Step "Démarrage Ollama serve…"
    Start-Process -FilePath $exe -ArgumentList "serve" -WindowStyle Minimized | Out-Null
    $deadline = (Get-Date).AddSeconds(45)
    while ((Get-Date) -lt $deadline) {
        if (Test-OllamaReady) { return $true }
        Start-Sleep -Milliseconds 500
    }
    return $false
}

function Pull-OllamaModels {
    if ($SkipModels) { return }
    $exe = Find-OllamaExe
    if (-not $exe) { return }
    $models = @("nemotron-nano:9b", "qwen2.5:3b")
    if ($Manifest.components.ollama.default_models) {
        $models = @($Manifest.components.ollama.default_models)
    }
    foreach ($m in $models) {
        Write-Step "Pull modèle Ollama : $m (peut prendre plusieurs minutes)…"
        & $exe pull $m
        if ($LASTEXITCODE -eq 0) {
            Write-Ok "modèle $m prêt"
            return
        }
    }
    Write-Warn "Aucun modèle téléchargé — lance plus tard : ollama pull nemotron-nano:9b"
}

function Install-FFmpegPortable {
    $relPath = "ffmpeg\ffmpeg-8.1.2-essentials_build\bin\ffmpeg.exe"
    if ($Manifest.components.ffmpeg.relative_path) {
        $relPath = $Manifest.components.ffmpeg.relative_path -replace "/", "\"
    }
    $dest = Join-Path $RepoRoot $relPath
    if (Test-Path $dest) {
        Write-Ok "FFmpeg déjà présent"
        return $true
    }
    $url = "https://www.gyan.dev/ffmpeg/builds/packages/ffmpeg-8.1.2-essentials_build.zip"
    if ($Manifest.components.ffmpeg.download_url) {
        $url = $Manifest.components.ffmpeg.download_url
    }
    Write-Step "Téléchargement FFmpeg portable…"
    $zip = Join-Path $env:TEMP "ffmpeg-gaia.zip"
    $extract = Join-Path $env:TEMP "ffmpeg-gaia-extract"
    try {
        Invoke-WebRequest -Uri $url -OutFile $zip -UseBasicParsing
        if (Test-Path $extract) { Remove-Item -Recurse -Force $extract }
        Expand-Archive -Path $zip -DestinationPath $extract -Force
        $folder = Get-ChildItem $extract -Directory | Where-Object { $_.Name -like "ffmpeg*" } | Select-Object -First 1
        if (-not $folder) { throw "Archive FFmpeg invalide" }
        $targetDir = Join-Path $RepoRoot "ffmpeg"
        New-Item -ItemType Directory -Force -Path $targetDir | Out-Null
        $final = Join-Path $targetDir $folder.Name
        if (Test-Path $final) { Remove-Item -Recurse -Force $final }
        Move-Item $folder.FullName $final
        Write-Ok "FFmpeg installé : $final"
        return $true
    } catch {
        Write-Warn "FFmpeg non installé : $($_.Exception.Message)"
        Write-Warn "Optionnel — vision/caméra limitée sans FFmpeg."
        return $false
    } finally {
        Remove-Item $zip -ErrorAction SilentlyContinue
        Remove-Item $extract -Recurse -Force -ErrorAction SilentlyContinue
    }
}

function Initialize-GaiaBase {
    Write-Step "Initialisation GAIA_BASE : $GaiaBase"
    $dirs = @("config", "state", "faces", "models", "memory", "logs", "agenda", "docs", "assets", "repos")
    if ($Manifest.gaia_base.directories) {
        $dirs = @($Manifest.gaia_base.directories)
    }
    foreach ($d in $dirs) {
        $p = Join-Path $GaiaBase $d
        New-Item -ItemType Directory -Force -Path $p | Out-Null
    }

    $cfgPath = Join-Path $GaiaBase "config\gaia.json"
    if (-not (Test-Path $cfgPath)) {
        if (Test-Path $ConfigTemplate) {
            $tpl = Get-Content $ConfigTemplate -Raw
            $tpl = $tpl.Replace("{{GAIA_BASE}}", ($GaiaBase -replace "\\", "\\"))
            $tpl | Set-Content -Path $cfgPath -Encoding UTF8
        } else {
            @{
                base      = $GaiaBase
                ui_mode   = "novice"
                ollama_base = "http://127.0.0.1:11434"
                chat_model  = "nemotron-nano:9b"
            } | ConvertTo-Json | Set-Content -Path $cfgPath -Encoding UTF8
        }
        Write-Ok "config créée : $cfgPath"
    } else {
        Write-Ok "config existante : $cfgPath"
    }

    # Variable utilisateur persistante
    [Environment]::SetEnvironmentVariable("GAIA_BASE", $GaiaBase, "User")
    $env:GAIA_BASE = $GaiaBase
    Write-Ok "GAIA_BASE=$GaiaBase (variable utilisateur)"
}

function New-GaiaShortcuts {
    if ($SkipShortcut) { return }
    Write-Step "Création raccourcis…"

    $desktop = [Environment]::GetFolderPath("Desktop")
    if (-not $desktop) { $desktop = Join-Path $env:USERPROFILE "Desktop" }

    $Wsh = New-Object -ComObject WScript.Shell
    $target = $null
    $workDir = $RepoRoot
    $icon = Join-Path $env:SystemRoot "System32\shell32.dll"

    $batPath = Join-Path $RepoRoot "Lancer-GaiaOpal.bat"
    $exePath = Join-Path $RepoRoot $GaiaExeName
    $distExe = Join-Path $RepoRoot "dist\Gaia-Opal-$GaiaVersion\$GaiaExeName"

    # Dev / clone : toujours le .bat (venv). L'EXE dist v11 est un stale shortcut.
    if (Test-Path $batPath) {
        $target = $batPath
    } elseif ($IsPostInstall -and (Test-Path $exePath)) {
        $target = $exePath
    } elseif (Test-Path $distExe) {
        $target = $distExe
    } else {
        Write-Warn "Aucun lanceur trouvé — raccourci non créé"
        return
    }

    foreach ($name in @("Ga-ia", "Gaia-Opal")) {
        $lnk = Join-Path $desktop "$name.lnk"
        $sc = $Wsh.CreateShortcut($lnk)
        $sc.TargetPath = $target
        $sc.WorkingDirectory = $workDir
        $sc.Description = "Ga-ia — assistant local Gaia-Opal"
        $sc.IconLocation = "$icon,13"
        $sc.Save()
        Write-Ok "Raccourci : $lnk"
    }
}

function Write-InstallReport {
    Write-Host ""
    Write-Host "═══════════════════════════════════════════════════════" -ForegroundColor DarkGray
    Write-Host "  Ga-ia — installation terminée" -ForegroundColor White
    Write-Host "═══════════════════════════════════════════════════════" -ForegroundColor DarkGray
    Write-Host "  GAIA_BASE  : $GaiaBase"
    Write-Host "  Version    : $GaiaVersion"
    Write-Host "  EXE        : $GaiaExeName"
    Write-Host "  Config     : $GaiaBase\config\gaia.json"
    Write-Host "  Log        : $LogFile"
    if (Test-Path $VenvPython) {
        Write-Host "  Python venv: $VenvDir"
    }
    if (Find-OllamaExe) {
        Write-Host "  Ollama     : http://127.0.0.1:11434"
    } else {
        Write-Host "  Ollama     : NON INSTALLÉ — chat limité" -ForegroundColor Yellow
    }
    Write-Host ""
    Write-Host "  Lancer :" -ForegroundColor Cyan
    if ($IsPostInstall) {
        Write-Host "    Menu Démarrer → Gaia-Opal"
    } else {
        Write-Host "    .\Lancer-GaiaOpal.bat"
        Write-Host "    .\Lancer-GaiaOpal-Mode-Simple.bat   (famille)"
        Write-Host "    .\Lancer-GaiaOpal-Avec-Ollama.bat   (avec modèles)"
    }
    Write-Host "═══════════════════════════════════════════════════════" -ForegroundColor DarkGray
}

# ── Main ─────────────────────────────────────────────────────────────────────

Write-Host ""
Write-Host "  Ga-ia — Installateur complet v$GaiaVersion" -ForegroundColor Cyan
Write-Host "  Mode : $Mode" -ForegroundColor DarkGray
Write-Host ""

New-Item -ItemType Directory -Force -Path (Split-Path $LogFile) | Out-Null
Add-Content -Path $LogFile -Value "=== Setup-Gaia $Mode $(Get-Date -Format o) ==="

Initialize-GaiaBase

if ($NeedsPython) {
    if (-not (Install-Python311)) {
        Write-Err "Python 3.11 requis en mode $Mode"
        exit 2
    }
    if (-not (Initialize-Venv)) {
        Write-Err "Échec création venv"
        exit 3
    }
} elseif ($IsPostInstall) {
    Write-Ok "Mode installé — Python inclus dans $GaiaExeName"
}

if (-not $SkipOllama) {
    [void](Install-Ollama)
    [void](Start-OllamaIfNeeded)
    Pull-OllamaModels
}

if (-not $SkipFFmpeg) {
    [void](Install-FFmpegPortable)
}

New-GaiaShortcuts
Write-InstallReport

exit 0
