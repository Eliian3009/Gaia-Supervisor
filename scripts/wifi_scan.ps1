# Wi-Fi scan via WMI (no elevation, no location service required)
# Save as wifi_scan.ps1 and run with: powershell -NoProfile -ExecutionPolicy Bypass -File wifi_scan.ps1

$ErrorActionPreference = "SilentlyContinue"

# Method 1: WMI MSNdis_80211_ServiceSetIdentifier
Write-Output "=== WMI Method ==="
try {
    $networks = Get-WmiObject -Namespace root\wmi -Class MSNdis_80211_ServiceSetIdentifier -ErrorAction Stop
    foreach ($net in $networks) {
        $ssidBytes = $net.NdisSsid[1..($net.NdisSsid[0])]
        $ssid = [System.Text.Encoding]::ASCII.GetString($ssidBytes)
        if ($ssid) { Write-Output "SSID: $ssid" }
    }
} catch {
    Write-Output "WMI Error: $_"
}

# Method 2: Native Wifi API via COM
Write-Output "=== Native Wifi API ==="
try {
    $wlan = New-Object -ComObject WlanScript.WlanManager
    $interfaces = $wlan.EnumInterfaces()
    foreach ($iface in $interfaces) {
        $networks = $iface.GetAvailableNetworkList(0)
        foreach ($net in $networks) {
            $ssid = [System.Text.Encoding]::ASCII.GetString($net.dot11Ssid.ucSSID)
            Write-Output "SSID: $ssid | Signal: $($net.wlanSignalQuality)"
        }
    }
} catch {
    Write-Output "Native API Error: $_"
}

# Method 3: netsh (requires location service)
Write-Output "=== netsh Method ==="
$result = netsh wlan show networks mode=bssid 2>&1
if ($LASTEXITCODE -eq 0) {
    $result
} else {
    Write-Output "netsh failed (requires location service + elevation)"
}

# Method 4: Get-NetAdapter (basic info only)
Write-Output "=== NetAdapter ==="
Get-NetAdapter -Name '*Wi-Fi*' -ErrorAction SilentlyContinue | Select-Object Name, Status, InterfaceDescription | Format-Table
