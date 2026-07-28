$ErrorActionPreference = 'Continue'
Write-Host "=== Volume F: ==="
$v = Get-Volume -DriveLetter F -ErrorAction SilentlyContinue
if ($v) {
    Write-Host ("Lettre: " + $v.DriveLetter + "  Label: " + $v.FileSystemLabel + "  Type: " + $v.DriveType + "  Taille: " + [math]::Round($v.Size/1GB,1) + " Go")
} else {
    Write-Host "F: NON present (cle non branchee ou autre lettre)"
}

Write-Host "=== Contenu racine F: ==="
if (Test-Path 'F:\') {
    Get-ChildItem 'F:\' | ForEach-Object {
        $t = if ($_.PSIsContainer) { 'DOSSIER' } else { [math]::Round($_.Length/1KB,1) + ' Ko' }
        Write-Host ("  " + $_.Name + "  [" + $t + "]")
    }
} else {
    Write-Host "F:\ inaccessible"
}
