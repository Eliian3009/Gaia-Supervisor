$Puissance = '10.0.0.1'
Write-Host "=== PING $Puissance ==="
if (Test-Connection -ComputerName $Puissance -Count 3 -Quiet) { Write-Host "  OK: $Puissance joignable (ICMP)" } else { Write-Host "  ECHEC: $Puissance injoignable (ICMP)" }

Write-Host "=== TEST SMB/445 vers $Puissance ==="
$tc = Test-NetConnection -ComputerName $Puissance -Port 445 -InformationLevel Quiet -WarningAction SilentlyContinue
Write-Host ("  TCP 445 : " + $(if ($tc) {'OUVERT'} else {'ferme/injoignable'}))

Write-Host "=== PARTAGES DISPONIBLES SUR $Puissance ==="
try {
  $sh = Get-SmbShare -CimSession $Puissance -ErrorAction Stop
  $sh | Select-Object Name, Path | Format-Table -AutoSize | Out-String -Width 200
} catch {
  try {
    net view "\\$Puissance" 2>&1 | Out-String -Width 200
  } catch { Write-Host ("  impossible lister: " + $_.Exception.Message) }
}

Write-Host "=== TEST CHEMINS PARTAGE ==="
foreach ($s in @('GaiaShare','Gaia')) {
  $p = "\\$Puissance\$s"
  if (Test-Path $p) { Write-Host ("  OK accessible: $p") } else { Write-Host ("  non accessible: $p") }
}
