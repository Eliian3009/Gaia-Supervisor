# build_opal_exe.ps1 — Build Gaia-OS.exe (PyInstaller) + copie sur le Bureau
# À lancer SUR le Mini-PC Windows (pas cloud Linux).
# Prérequis: D:\Gaia\.venv + pyinstaller

param(
    [switch]$Clean,
    [switch]$NoCopyDesktop
)

$ErrorActionPreference = 'Stop'
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $Here) { $Here = Get-Location }

$VenvPython = 'D:\Gaia\.venv\Scripts\python.exe'
$VenvPyI = 'D:\Gaia\.venv\Scripts\pyinstaller.exe'
$DistDir = Join-Path $Here 'dist'
$BuildDir = Join-Path $Here 'build'
$Spec = Join-Path $Here 'build_opal_exe.spec'
$ExeName = 'Gaia-OS.exe'

if (-not (Test-Path $VenvPython)) {
    Write-Error "Venv introuvable: $VenvPython"
    exit 1
}
if (-not (Test-Path $VenvPyI)) {
    Write-Host "Installation pyinstaller..." -ForegroundColor Cyan
    & $VenvPython -m pip install pyinstaller -q
}

if ($Clean) {
    Remove-Item -Recurse -Force $DistDir, $BuildDir -ErrorAction SilentlyContinue
}

Write-Host "Build Gaia-OS.exe (native gaia_opal)..." -ForegroundColor Cyan
& $VenvPython -m PyInstaller --noconfirm $Spec
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$Built = Join-Path $DistDir $ExeName
if (-not (Test-Path $Built)) {
    Write-Error "Exe introuvable: $Built"
    exit 1
}

if (-not $NoCopyDesktop) {
    $Desktop = [Environment]::GetFolderPath('Desktop')
    if (-not $Desktop) { $Desktop = Join-Path $env:USERPROFILE 'Desktop' }
    $Dest = Join-Path $Desktop $ExeName
    Copy-Item -Force $Built $Dest
    Write-Host "Copie Bureau: $Dest" -ForegroundColor Green
}

Write-Host "OK: $Built" -ForegroundColor Green
exit 0
