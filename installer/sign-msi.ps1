# Signe le MSI/EXE Gaia-Opal (optionnel — M3)
param(
    [Parameter(Mandatory = $true)]
    [string]$Path
)
$ErrorActionPreference = "Stop"
$cert = $env:GAIA_SIGN_CERT
$ts = $env:GAIA_SIGN_TS
if (-not $cert) {
    Write-Host "[Gaia] GAIA_SIGN_CERT non défini — MSI non signé (OK en dev)."
    Write-Host "Voir installer/SIGN-MSI.md"
    exit 0
}
$signtool = Get-Command signtool.exe -ErrorAction SilentlyContinue
if (-not $signtool) {
    Write-Error "signtool.exe introuvable (Windows SDK)"
}
$args = @("sign", "/fd", "SHA256", "/a", "/n", $cert, "/tr", ($ts ?? "http://timestamp.digicert.com"), "/td", "SHA256", $Path)
& signtool @args
Write-Host "[Gaia] Signé : $Path"
