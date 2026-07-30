<#
.SYNOPSIS  Verification post-setup Mini-PC (a lancer sur le Mini-PC)
#>
Write-Host "=== DIAG MINI-PC ===" -ForegroundColor Cyan

# 1) Partage SMB
Write-Host "`n[1] Partage SMB Gaia..."
$share = Get-SmbShare -Name "Gaia" -ErrorAction SilentlyContinue
if ($share) { Write-Host "  OK: $($share.Path) -> $($share.Name)" } else { Write-Host "  MANQUANT: partage Gaia non trouve" }

# 2) Dossier C:\Gaia
Write-Host "`n[2] Dossier C:\Gaia..."
if (Test-Path "C:\Gaia") { Write-Host "  OK: existe" } else { Write-Host "  MANQUANT" }

# 3) Firewall partage fichiers
Write-Host "`n[3] Firewall partage fichiers..."
$fw = Get-NetFirewallRule -DisplayGroup "File and Printer Sharing" -ErrorAction SilentlyContinue | Where-Object { $_.Enabled -eq 'True' -and $_.Direction -eq 'Inbound' }
if ($fw) { Write-Host "  OK: $($fw.Count) regles actives" } else { Write-Host "  INACTIF" }

# 4) Service WinRM
Write-Host "`n[4] Service WinRM..."
$svc = Get-Service WinRM -ErrorAction SilentlyContinue
if ($svc) { Write-Host "  Status: $($svc.Status) | Startup: $($svc.StartType)" } else { Write-Host "  SERVICE INTROUVABLE" }

# 5) Listener WinRM
Write-Host "`n[5] Listener WinRM..."
try { $listeners = winrm enumerate winrm/config/Listener 2>$null; Write-Host "  $($listeners.Count) listener(s)" } catch { Write-Host "  ERREUR: $_" }

# 6) TrustedHosts
Write-Host "`n[6] TrustedHosts..."
try { $th = Get-Item WSMan:\localhost\Client\TrustedHosts -ErrorAction Stop; Write-Host "  Value: $($th.Value)" } catch { Write-Host "  ERREUR: $_" }

# 7) Firewall WinRM
Write-Host "`n[7] Firewall WinRM..."
$fw2 = Get-NetFirewallRule -DisplayGroup "Windows Remote Management" -ErrorAction SilentlyContinue | Where-Object { $_.Enabled -eq 'True' -and $_.Direction -eq 'Inbound' }
if ($fw2) { Write-Host "  OK: $($fw2.Count) regles actives" } else { Write-Host "  INACTIF" }

# 8) Test SMB local
Write-Host "`n[8] Test SMB local (\\$env:COMPUTERNAME\Gaia)..."
if (Test-Path "\\$env:COMPUTERNAME\Gaia") { Write-Host "  OK accessible" } else { Write-Host "  ECHEC" }

Write-Host "`n=== FIN DIAG ==="
Read-Host "Entree pour fermer"