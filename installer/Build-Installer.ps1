<#
.SYNOPSIS
  Build-Installer.ps1 -- Pipeline complet : PyInstaller EXE + MSI Inno Setup.

.DESCRIPTION
  1. pyinstaller build_opal.spec -> dist/Gaia-Opal-<version>/Gaia-Opal-<version>.exe
  2. iscc installer\gaia_opal.iss -> dist/installer/Gaia-Opal-Setup-<version>.exe

.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File .\installer\Build-Installer.ps1
#>
[CmdletBinding()]
param(
    [switch]$SkipPyInstaller,
    [switch]$SkipMsi,
    [switch]$Clean
)

$ErrorActionPreference = "Stop"
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$Repo = (Resolve-Path (Join-Path $Here "..")).Path
$VersionFile = Join-Path $Repo "VERSION"
$Version = "1.2.0-opal"
if (Test-Path $VersionFile) {
    $Version = (Get-Content $VersionFile -Raw).Trim()
}
$DistStamp = "Gaia-Opal-$Version"
$ExeName = "$DistStamp.exe"
$MsiName = "Gaia-Opal-Setup-$Version.exe"

Write-Host "Ga-ia Build Installer v$Version" -ForegroundColor Cyan

# Python / venv
$VenvPy = Join-Path $Repo ".venv\Scripts\python.exe"
$GaiaVenv = "D:\Gaia\.venv\Scripts\python.exe"
if (Test-Path $GaiaVenv) { $VenvPy = $GaiaVenv }
elseif (-not (Test-Path $VenvPy)) {
    $sysPy = Get-Command python -ErrorAction SilentlyContinue
    if ($sysPy) { $VenvPy = $sysPy.Source }
    else { Write-Error "Python introuvable. Lance d'abord Install-Gaia.bat" }
}

if ($Clean) {
    Remove-Item -Recurse -Force (Join-Path $Repo "dist"), (Join-Path $Repo "build") -ErrorAction SilentlyContinue
    # Anciens artefacts sans version (legacy)
    Get-ChildItem -Path (Join-Path $Repo "dist") -Filter "Gaia-Opal" -Directory -ErrorAction SilentlyContinue |
        Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
}

if (-not $SkipPyInstaller) {
    Write-Host "[1/2] PyInstaller build_opal.spec..." -ForegroundColor Cyan
    & $VenvPy -m pip install pyinstaller -q
    $env:GAIA_BASE = $Repo
    Push-Location $Repo
    & $VenvPy -m PyInstaller build_opal.spec --noconfirm --clean
    Pop-Location
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    $exe = Join-Path $Repo "dist\$DistStamp\$ExeName"
    if (-not (Test-Path $exe)) { Write-Error "EXE absent : $exe" }
    Write-Host "OK EXE : $exe" -ForegroundColor Green
}

if (-not $SkipMsi) {
    $iscc = Get-Command iscc -ErrorAction SilentlyContinue
    if (-not $iscc) {
        $isccPath = "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe"
        if (Test-Path $isccPath) { $iscc = @{ Source = $isccPath } }
    }
    if (-not $iscc) {
        Write-Warn "Inno Setup 6 (iscc) absent -- installe : https://jrsoftware.org/isdl.php"
        Write-Host "EXE seul disponible : dist\$DistStamp\$ExeName"
        exit 0
    }
    Write-Host "[2/2] Inno Setup gaia_opal.iss..." -ForegroundColor Cyan
    & $iscc.Source (Join-Path $Here "gaia_opal.iss") "/DMyAppVersion=$Version"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    $msi = Join-Path $Repo "dist\installer\$MsiName"
    Write-Host "OK MSI : $msi" -ForegroundColor Green
}

Write-Host ""
Write-Host "Artefacts :" -ForegroundColor White
Write-Host "  dist\$DistStamp\$ExeName"
Write-Host "  dist\installer\$MsiName"
exit 0
