Write-Host '=== INTERFACES ==='
Get-NetAdapter | Select-Object Name, Status, InterfaceDescription, LinkSpeed | Format-Table -AutoSize | Out-String -Width 200
Write-Host '=== IPs IPv4 ==='
Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -ne '127.0.0.1' } | Select-Object InterfaceAlias, IPAddress, PrefixLength | Format-Table -AutoSize | Out-String -Width 200
Write-Host '=== ROUTES 0.0.0.0 ==='
Get-NetRoute -DestinationPrefix '0.0.0.0/0' | Select-Object InterfaceAlias, NextHop, RouteMetric | Format-Table -AutoSize | Out-String -Width 200
Write-Host '=== SMB SHARES ==='
Get-SmbShare | Select-Object Name, Path, ShareType | Format-Table -AutoSize | Out-String -Width 200
Write-Host '=== WINRM SERVICE ==='
Get-Service WinRM | Select-Object Name, Status, StartType | Format-Table -AutoSize | Out-String -Width 200
