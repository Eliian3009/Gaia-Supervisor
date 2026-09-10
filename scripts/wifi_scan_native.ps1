# Wi-Fi scan via Native WLAN API (wlanapi.dll)
# No elevation required, no location service required
# Works on Windows 10+ with a Wi-Fi adapter

Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
using System.Text;

public class WlanApi
{
    [DllImport("wlanapi.dll")]
    public static extern int WlanOpenHandle(uint dwClientVersion, IntPtr pReserved, out uint pdwNegotiatedVersion, out IntPtr phClientHandle);
    
    [DllImport("wlanapi.dll")]
    public static extern int WlanEnumInterfaces(IntPtr hClientHandle, IntPtr pReserved, out IntPtr ppInterfaceList);
    
    [DllImport("wlanapi.dll", SetLastError = true)]
    public static extern int WlanGetAvailableNetworkList(IntPtr hClientHandle, ref Guid pInterfaceGuid, uint dwFlags, IntPtr pReserved, out IntPtr ppNetworkList);
    
    [DllImport("wlanapi.dll")]
    public static extern void WlanFreeMemory(IntPtr pMemory);
    
    [DllImport("wlanapi.dll")]
    public static extern int WlanCloseHandle(IntPtr hClientHandle, IntPtr pReserved);
}
"@

$clientHandle = [IntPtr]::Zero
$negotiatedVersion = 0
$result = [WlanApi]::WlanOpenHandle(2, [IntPtr]::Zero, [ref]$negotiatedVersion, [ref]$clientHandle)

if ($result -ne 0) {
    Write-Output '{"ok":false,"error":"WlanOpenHandle failed","networks":[]}'
    exit 1
}

$interfaceListPtr = [IntPtr]::Zero
$result = [WlanApi]::WlanEnumInterfaces($clientHandle, [IntPtr]::Zero, [ref]$interfaceListPtr)

if ($result -ne 0) {
    Write-Output '{"ok":false,"error":"WlanEnumInterfaces failed","networks":[]}'
    [WlanApi]::WlanCloseHandle($clientHandle, [IntPtr]::Zero)
    exit 1
}

$numInterfaces = [System.Runtime.InteropServices.Marshal]::ReadInt32($interfaceListPtr, 0)
$results = @()

# WLAN_INTERFACE_INFO: Guid(16) + WCHAR[256](512) + int(4) = 532 bytes
$ifaceSize = 16 + 512 + 4

for ($i = 0; $i -lt $numInterfaces; $i++) {
    $ifacePtr = [IntPtr]::Add($interfaceListPtr, 8 + $i * $ifaceSize)
    $ifaceGuid = [System.Runtime.InteropServices.Marshal]::PtrToStructure($ifacePtr, [Type][Guid])
    
    $networkListPtr = [IntPtr]::Zero
    $result = [WlanApi]::WlanGetAvailableNetworkList($clientHandle, [ref]$ifaceGuid, 1, [IntPtr]::Zero, [ref]$networkListPtr)

    if ($result -eq 0 -and $networkListPtr -ne [IntPtr]::Zero) {
        $numNetworks = [System.Runtime.InteropServices.Marshal]::ReadInt32($networkListPtr, 0)
        
        # WLAN_AVAILABLE_NETWORK: WCHAR[256](512) + DOT11_SSID(36) + int(4) + uint(4) + bool(4) + int(4) + uint(4) + int[8](32) + bool(4) + bool(4) + int(4) + int(4) + uint(4) + uint(4) = 628 bytes
        $netSize = 628
        
        for ($j = 0; $j -lt $numNetworks; $j++) {
            $netPtr = [IntPtr]::Add($networkListPtr, 8 + $j * $netSize)
            
            # SSID at offset 512: uSSIDLength(4) + ucSSID(32)
            $ssidLength = [System.Runtime.InteropServices.Marshal]::ReadInt32($netPtr, 512)
            if ($ssidLength -gt 32) { $ssidLength = 32 }
            $ssid = ""
            if ($ssidLength -gt 0) {
                $ssidBytes = New-Object byte[] $ssidLength
                [System.Runtime.InteropServices.Marshal]::Copy([IntPtr]::Add($netPtr, 516), $ssidBytes, 0, $ssidLength)
                $ssid = [System.Text.Encoding]::ASCII.GetString($ssidBytes)
            }
            
            if ($ssid) {
                $signal = [System.Runtime.InteropServices.Marshal]::ReadInt32($netPtr, 604)
                $authCode = [System.Runtime.InteropServices.Marshal]::ReadInt32($netPtr, 612)
                $auth = switch ($authCode) {
                    1 { "Open" }
                    2 { "WPA2-Personal" }
                    3 { "WPA2-Enterprise" }
                    4 { "WPA3-Personal" }
                    5 { "WPA3-Enterprise" }
                    default { "Unknown" }
                }
                
                $results += [PSCustomObject]@{
                    ssid = $ssid
                    signal = $signal
                    auth = $auth
                    security = $auth
                    bssid = "00:00:00:00:00:00"
                    channel = 0
                }
            }
        }
        
        [WlanApi]::WlanFreeMemory($networkListPtr)
    }
}

[WlanApi]::WlanFreeMemory($interfaceListPtr)
[WlanApi]::WlanCloseHandle($clientHandle, [IntPtr]::Zero)

if ($results.Count -gt 0) {
    $results | Sort-Object signal -Descending | ForEach-Object {
        "$($_.ssid)|$($_.signal)|$($_.auth)|$($_.bssid)|$($_.channel)"
    }
} else {
    Write-Output "NO_NETWORKS"
}
