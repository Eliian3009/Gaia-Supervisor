# Recrée le raccourci Bureau vers Lancer-GaiaOpal.bat (pas dist\Gaia-Opal-v11*.exe).
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
if (Test-Path (Join-Path $Root "scripts\create_shortcut.py")) {
    $py = Join-Path $Root ".venv\Scripts\python.exe"
    if (-not (Test-Path $py)) { $py = "python" }
    & $py (Join-Path $Root "scripts\create_shortcut.py")
    exit $LASTEXITCODE
}
Write-Error "scripts/create_shortcut.py introuvable"
exit 1
