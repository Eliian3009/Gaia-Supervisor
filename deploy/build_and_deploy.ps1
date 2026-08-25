<# deploy/build_and_deploy.ps1
# Build Gaia-Opal puis deploie sur le Bureau (dossier + raccourci).
# Usage (depuis le dossier racine du repo) :
#   powershell -ExecutionPolicy Bypass -File deploy\build_and_deploy.ps1
# Ou via Hermes : cmd /c "cd /d C:\Users\sangoku\Gaia-Supervisor && powershell -F deploy\build_and_deploy.ps1"
#>
param([switch]$SkipBuild)
$ErrorActionPreference = 'Stop'
$Repo = Split-Path -Parent $MyInvocation.MyCommand.Path
$Repo = Split-Path -Parent $Repo   # remonte de deploy/ vers racine
$VenvPy = Join-Path $Repo '.venv\Scripts\python.exe'
$Spec = Join-Path $Repo 'build_opal.spec'
$DesktopDir = Join-Path $env:USERPROFILE 'Desktop'
$DestDir = Join-Path $DesktopDir 'Gaia-Opal-1.0_Final'
$DestExe = Join-Path $DestDir 'Gaia-Opal-1.0_Final.exe'
$Link = Join-Path $DesktopDir 'Gaia-Opal-1.0_Final.lnk'

# 1) kill ancien exe
$proc = Get-Process -Name 'Gaia-Opal-1.0_Final' -ErrorAction SilentlyContinue
if ($proc) { $proc | Stop-Process -Force; Start-Sleep -Seconds 2 }

# 2) build
if (-not $SkipBuild) {
    Write-Host '[1/3] Build PyInstaller...'
    & $VenvPy -m PyInstaller --noconfirm $Spec
    if ($LASTEXITCODE -ne 0) { Write-Error 'Build echoue'; exit 1 }
}

# 3) copie vers Bureau
Write-Host '[2/3] Copie vers Bureau...'
if (Test-Path $DestDir) { Remove-Item -Recurse -Force $DestDir }
Copy-Item -Recurse (Join-Path $Repo 'dist\Gaia-Opal-1.0_Final') $DestDir

# 4) raccourci
Write-Host '[3/3] Raccourci Bureau...'
$shell = New-Object -ComObject WScript.Shell
$s = $shell.CreateShortcut($Link)
$s.TargetPath = $DestExe
$s.WorkingDirectory = $DestDir
$s.Description = 'Gaia-Opal 1.0 Final (build local)'
$s.IconLocation = $DestExe + ',0'
$s.Save()
Write-Host "Deploie : $Link -> $DestExe"
