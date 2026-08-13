# Creer-Raccourci-Bureau.ps1
# PowerShell 5.1 natif. Cree un raccourci "Gaia-Opal (Log)" sur le Bureau
# qui pointe vers Lancer-GaiaOpal-Log.bat (demarre + log erreurs/actions).
$ErrorActionPreference = "Stop"

$Repo   = "C:\Users\sangoku\Documents\Ga-ia-Zro"
$Bat    = Join-Path $Repo "Lancer-GaiaOpal-Log.bat"
$Bureau = [Environment]::GetFolderPath("Desktop")
$Lnk    = Join-Path $Bureau "Gaia-Opal (Log).lnk"

if (-not (Test-Path $Bat)) {
    Write-Host "Lanceur introuvable: $Bat" -ForegroundColor Red
    exit 1
}

$Wsh = New-Object -ComObject WScript.Shell
$sc  = $Wsh.CreateShortcut($Lnk)
$sc.TargetPath      = $Bat
$sc.WorkingDirectory = $Repo
$sc.Description      = "Gaia-Opal avec journal des erreurs et actions (logs/)"
$sc.IconLocation     = "shell32.dll,21"
$sc.Save()

Write-Host "Raccourci cree: $Lnk" -ForegroundColor Green
Write-Host "Log erreurs : $Repo\logs\gaia-opal-*.log" -ForegroundColor Cyan
Write-Host "Log actions  : $Repo\logs\actions-*.log" -ForegroundColor Cyan
