$ErrorActionPreference = 'Stop'
$ws = New-Object -ComObject WScript.Shell
$lnkPath = Join-Path ([Environment]::GetFolderPath('Desktop')) 'Config-Reseau-MiniPC.lnk'
$target = '%CD%\_run_setup.bat'
if (-not (Test-Path $target)) { Write-Host "CIBLE ABSENTE: $target" -ForegroundColor Red; exit 1 }
$lnk = $ws.CreateShortcut($lnkPath)
$lnk.TargetPath = $target
$lnk.WorkingDirectory = '%CD%'
$lnk.Description = 'Setup reseau Mini-PC (partage Gaia + WinRM)'
$lnk.Save()
Write-Host "Raccourci cree: $lnkPath" -ForegroundColor Green
