# Wi-Fi scan via Native WLAN API (wlanapi.dll) - Correct struct offsets
# No elevation required, no location service required
# Works on Windows 10+ with a Wi-Fi adapter

Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
using System.Text;

public class WlanNative
{
    [DllImport("wlanapi.dll", SetLastError = true)]
    public static extern int WlanOpenHandle(uint dwClientVersion, IntPtr pReserved, out uint pdwNegotiatedVersion, out IntPtr phClientHandle);

    [DllImport("wlanapi.dll", SetLastError = true)]
    public static extern int WlanEnumInterfaces(IntPtr hClientHandle, IntPtr pReserved, out IntPtr ppInterfaceList);

    [DllImport("wlanapi.dll", SetLastError = true)]
    public static extern int WlanGetAvailableNetworkList(IntPtr hClientHandle, ref Guid pInterfaceGuid, uint dwFlags, IntPtr pReserved, out IntPtr ppNetworkList);

    [DllImport("wlanapi.dll")]
    public static extern void WlanFreeMemory(IntPtr pMemory);

    [DllImport("wlanapi.dll")]
    public static extern int WlanCloseHandle(IntPtr hClientHandle, IntPtr pReserved);
}
"@ -ErrorAction Stop

# Open WLAN handle
$negotiatedVersion = 0
$clientHandle = [IntPtr]::Zero
$result = [WlanNative]::WlanOpenHandle(2, [IntPtr]::Zero, [ref]$negotiatedVersion, [ref]$clientHandle)

if ($result -ne 0) {
    Write-Output "ERROR: WlanOpenHandle failed with code $result"
    exit 1
}

# Enumerate interfaces
$interfaceListPtr = [IntPtr]::Zero
$result = [WlanNative]::WlanEnumInterfaces($clientHandle, [IntPtr]::Zero, [ref]$interfaceListPtr)

if ($result -ne 0) {
    Write-Output "ERROR: WlanEnumInterfaces failed with code $result"
    [WlanNative]::WlanCloseHandle($clientHandle, [IntPtr]::Zero)
    exit 1
}

# Parse interface list
# Structure: uint dwNumberOfItems (4 bytes), uint dwIndex (4 bytes), then array of WLAN_INTERFACE_INFO
$numInterfaces = [System.Runtime.InteropServices.Marshal]::ReadInt32($interfaceListPtr, 0)
$results = @()

# WLAN_INTERFACE_INFO: Guid(16 bytes) + WCHAR[256](512 bytes) + int(4 bytes) = 532 bytes
$ifaceSize = 16 + 512 + 4

for ($i = 0; $i -lt $numInterfaces; $i++) {
    $ifacePtr = [IntPtr]::Add($interfaceListPtr, 8 + $i * $ifaceSize)
    $ifaceGuid = [System.Runtime.InteropServices.Marshal]::PtrToStructure($ifacePtr, [Type][Guid])
    
    # Get available networks for this interface
    $networkListPtr = [IntPtr]::Zero
    $result = [WlanNative]::WlanGetAvailableNetworkList($clientHandle, [ref]$ifaceGuid, 1, [IntPtr]::Zero, [ref]$networkListPtr)

    if ($result -eq 0 -and $networkListPtr -ne [IntPtr]::Zero) {
        $numNetworks = [System.Runtime.InteropServices.Marshal]::ReadInt32($networkListPtr, 0)
        
        # WLAN_AVAILABLE_NETWORK struct size:
        # strProfileName: WCHAR[256] = 512 bytes (offset 0)
        # dot11Ssid: ULONG(4) + UCHAR[32](32) = 36 bytes (offset 512)
        # dot11BssType: int = 4 bytes (offset 548)
        # uNumberOfBssids: ULONG = 4 bytes (offset 552)
        # bNetworkConnectable: BOOL = 4 bytes (offset 556)
        # wlanNotConnectableReason: int = 4 bytes (offset 560)
        # uNumberOfPhyTypes: ULONG = 4 bytes (offset 564)
        # dot11PhyTypes: int[8] = 32 bytes (offset 568)
        # bMorePhyTypes: BOOL = 4 bytes (offset 600)
        # wlanSignalQuality: ULONG = 4 bytes (offset 604)
        # bSecurityEnabled: BOOL = 4 bytes (offset 608)
        # dot11DefaultAuthAlgorithm: int = 4 bytes (offset 612)
        # dot11DefaultCipherAlgorithm: int = 4 bytes (offset 616)
        # dwFlags: DWORD = 4 bytes (offset 620)
        # dwReserved: DWORD = 4 bytes (offset 624)
        # Total: 628 bytes
        $netSize = 628
        
        for ($j = 0; $j -lt $numNetworks; $j++) {
            $netPtr = [IntPtr]::Add($networkListPtr, 8 + $j * $netSize)
            
            # Read SSID at offset 512 (after strProfileName)
            # DOT11_SSID: uSSIDLength (4 bytes) + ucSSID (32 bytes)
            $ssidLength = [System.Runtime.InteropServices.Marshal]::ReadInt32($netPtr, 512)
            if ($ssidLength -gt 32) { $ssidLength = 32 }
            $ssid = ""
            if ($ssidLength -gt 0) {
                $ssidBytes = New-Object byte[] $ssidLength
                [System.Runtime.InteropServices.Marshal]::Copy([IntPtr]::Add($netPtr, 516), $ssidBytes, 0, $ssidLength)
                $ssid = [System.Text.Encoding]::ASCII.GetString($ssidBytes)
            }
            
            if ($ssid) {
                # Read signal quality at offset 604
                $signal = [System.Runtime.InteropServices.Marshal]::ReadInt32($netPtr, 604)
                
                # Read auth algorithm at offset 612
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
        
        [WlanNative]::WlanFreeMemory($networkListPtr)
    }
}

# Cleanup
[WlanNative]::WlanFreeMemory($interfaceListPtr)
[WlanNative]::WlanCloseHandle($clientHandle, [IntPtr]::Zero)

# Output results
if ($results.Count -gt 0) {
    $results | Sort-Object signal -Descending | ForEach-Object {
        "$($_.ssid)|$($_.signal)|$($_.auth)|$($_.bssid)|$($_.channel)"
    }
} else {
    Write-Output "NO_NETWORKS"
}
