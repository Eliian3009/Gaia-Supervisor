$ErrorActionPreference = 'Continue'
Write-Host ("PS intégré: " + $PSVersionTable.PSVersion.ToString())

# PowerShell 7 deja la ?
$pwsh = Get-Command pwsh.exe -ErrorAction SilentlyContinue
if ($pwsh) {
    Write-Host ("pwsh deja present: " + $pwsh.Version.ToString())
    exit 0
}
Write-Host "pwsh NON installe -> installation via winget..."

# installe Microsoft.PowerShell (PowerShell 7)
try {
    winget install --id Microsoft.PowerShell --source winget --exact --accept-package-agreements --accept-source-agreements --silent
    Write-Host "INSTALL LANCÉ. Redemarre le terminal pour utiliser 'pwsh'."
} catch {
    Write-Host ("ECHEC winget: " + $_.Exception.Message)
}
