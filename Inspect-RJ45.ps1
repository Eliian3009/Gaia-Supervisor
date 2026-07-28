$ErrorActionPreference = 'Continue'
# inspecte l'interface Ethernet (RJ45) de cette machine
$if = Get-NetAdapter | Where-Object { $_.Name -eq 'Ethernet' -and $_.Status -eq 'Up' } | Select-Object -First 1
if (-not $if) {
    $if = Get-NetAdapter | Where-Object { $_.Status -eq 'Up' -and $_.Name -notmatch 'Wi-?Fi|WLAN|vEthernet|Loopback' } | Select-Object -First 1
}
Write-Host ("Interface: " + $if.Name + " (" + $if.InterfaceDescription + ")")
$idx = $if.InterfaceIndex
Get-NetIPAddress -InterfaceIndex $idx -AddressFamily IPv4 -ErrorAction SilentlyContinue | ForEach-Object {
    Write-Host ("  IP: " + $_.IPAddress + "/" + $_.PrefixLength + "  (DHCP=" + $_.PrefixOrigin + ")")
}
Get-NetRoute -InterfaceIndex $idx -DestinationPrefix '0.0.0.0/0' -ErrorAction SilentlyContinue | ForEach-Object {
    Write-Host ("  Passerelle: " + $_.NextHop)
}
Write-Host "--- fin inspection ---"
