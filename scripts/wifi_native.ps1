# Wi-Fi scan via Native Wifi API (COM) - No elevation, No location service required
# Requires Windows 10+ with a Wi-Fi adapter present
# Run: powershell -NoProfile -ExecutionPolicy Bypass -File wifi_native.ps1

$ErrorActionPreference = "SilentlyContinue"

function Convert-SSID {
    param([byte[]]$Bytes)
    $length = $Bytes[0]
    if ($length -gt 32) { $length = 32 }
    if ($length -eq 0) { return "" }
    return [System.Text.Encoding]::ASCII.GetString($Bytes, 1, $length)
}

# Create WLAN manager COM object
try {
    $wlan = New-Object -ComObject WlanScript.WlanManager
} catch {
    Write-Output "ERROR: Cannot create WlanScript.WlanManager. Make sure a Wi-Fi adapter is present."
    exit 1
}

# Enumerate interfaces
$interfaces = $wlan.EnumInterfaces()
if (-not $interfaces) {
    Write-Output "ERROR: No Wi-Fi interfaces found."
    exit 1
}

$results = @()

foreach ($iface in $interfaces) {
    $ifaceInfo = $iface.QueryInterface(0)
    Write-Output "Interface: $($ifaceInfo.strInterfaceDescription)"
    
    # Get available networks (flag 1 = include all ad-hoc networks)
    $networkList = $iface.GetAvailableNetworkList(1)
    
    if ($networkList) {
        for ($i = 0; $i -lt $networkList.dwNumberOfItems; $i++) {
            $network = $networkList.Network[$i]
            
            $ssid = Convert-SSID $network.dot11Ssid.ucSSID
            $signal = $network.wlanSignalQuality
            
            $auth = switch ($network.dot11DefaultAuthAlgorithm) {
                1 { "Open" }
                2 { "WPA2-Personal" }
                3 { "WPA2-Enterprise" }
                4 { "WPA3-Personal" }
                5 { "WPA3-Enterprise" }
                default { "Auth-$($network.dot11DefaultAuthAlgorithm)" }
            }
            
            $channel = 0
            if ($network.ulChCenterFrequency -gt 0) {
                $freq = $network.ulChCenterFrequency / 1000
                if ($freq -ge 2412 -and $freq -le 2484) {
                    $channel = [int](($freq - 2412) / 5) + 1
                } elseif ($freq -ge 5170 -and $freq -le 5825) {
                    $channel = [int](($freq - 5170) / 5) + 34
                }
            }
            
            $bssid = if ($network.bBssListCount -gt 0 -and $network.BssList) {
                $bss = $network.BssList[0]
                $mac = $bss.dot11Bssid
                "{0:X2}:{1:X2}:{2:X2}:{3:X2}:{4:X2}:{5:X2}" -f $mac[0], $mac[1], $mac[2], $mac[3], $mac[4], $mac[5]
            } else {
                "00:00:00:00:00:00"
            }
            
            if ($ssid) {
                $results += [PSCustomObject]@{
                    ssid = $ssid
                    signal = $signal
                    auth = $auth
                    security = $auth
                    bssid = $bssid
                    channel = $channel
                }
            }
        }
    }
}

# Output as JSON
if ($results.Count -gt 0) {
    $results | Sort-Object signal -Descending | ConvertTo-Json -Compress
} else {
    Write-Output '{"ok":false,"error":"No networks found","networks":[]}"
}
