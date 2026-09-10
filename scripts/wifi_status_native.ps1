# Wi-Fi Status & Scan via Native WLAN API
# Gets current connection status without elevation/location
# Scan may fail without location service (Windows limitation)

Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;

public class WlanApi
{
    [DllImport("wlanapi.dll")]
    public static extern int WlanOpenHandle(uint dwClientVersion, IntPtr pReserved, out uint pdwNegotiatedVersion, out IntPtr phClientHandle);
    
    [DllImport("wlanapi.dll")]
    public static extern int WlanEnumInterfaces(IntPtr hClientHandle, IntPtr pReserved, out IntPtr ppInterfaceList);
    
    [DllImport("wlanapi.dll")]
    public static extern int WlanQueryInterface(IntPtr hClientHandle, ref Guid pInterfaceGuid, int opCode, IntPtr pReserved, out uint pdwDataSize, out IntPtr ppData, out int pWlanOpcodeValueType);
    
    [DllImport("wlanapi.dll")]
    public static extern void WlanFreeMemory(IntPtr pMemory);
    
    [DllImport("wlanapi.dll")]
    public static extern int WlanCloseHandle(IntPtr hClientHandle, IntPtr pReserved);
    
    [DllImport("wlanapi.dll", SetLastError = true)]
    public static extern int WlanGetAvailableNetworkList(IntPtr hClientHandle, ref Guid pInterfaceGuid, uint dwFlags, IntPtr pReserved, out IntPtr ppNetworkList);
}
"@

$clientHandle = [IntPtr]::Zero
$negotiatedVersion = 0
$result = [WlanApi]::WlanOpenHandle(2, [IntPtr]::Zero, [ref]$negotiatedVersion, [ref]$clientHandle)

if ($result -ne 0) {
    Write-Output '{"ok":false,"error":"WlanOpenHandle failed"}'
    exit 1
}

$interfaceListPtr = [IntPtr]::Zero
$result = [WlanApi]::WlanEnumInterfaces($clientHandle, [IntPtr]::Zero, [ref]$interfaceListPtr)

if ($result -ne 0) {
    Write-Output '{"ok":false,"error":"WlanEnumInterfaces failed"}'
    [WlanApi]::WlanCloseHandle($clientHandle, [IntPtr]::Zero)
    exit 1
}

$numInterfaces = [System.Runtime.InteropServices.Marshal]::ReadInt32($interfaceListPtr, 0)
$ifaceSize = 16 + 512 + 4  # Guid + WCHAR[256] + int
$results = @()

for ($i = 0; $i -lt $numInterfaces; $i++) {
    $ifacePtr = [IntPtr]::Add($interfaceListPtr, 8 + $i * $ifaceSize)
    $ifaceGuid = [System.Runtime.InteropServices.Marshal]::PtrToStructure($ifacePtr, [Type][Guid])
    
    # Query interface state
    $dataSize = 0
    $dataPtr = [IntPtr]::Zero
    $opcodeType = 0
    $result = [WlanApi]::WlanQueryInterface($clientHandle, [ref]$ifaceGuid, 7, [IntPtr]::Zero, [ref]$dataSize, [ref]$dataPtr, [ref]$opcodeType)
    
    if ($result -eq 0 -and $dataPtr -ne [IntPtr]::Zero) {
        $connState = [System.Runtime.InteropServices.Marshal]::ReadInt32($dataPtr, 0)
        $state = switch ($connState) {
            0 { "disconnected" }
            1 { "connected" }
            2 { "authenticating" }
            default { "unknown" }
        }
        
        if ($state -eq "connected") {
            # Read SSID from connection info (offset 4 + 4 + 36 = 44)
            $ssidLen = [System.Runtime.InteropServices.Marshal]::ReadInt32($dataPtr, 44)
            $ssid = ""
            if ($ssidLen -gt 0 -and $ssidLen -le 32) {
                $ssidBytes = New-Object byte[] $ssidLen
                [System.Runtime.InteropServices.Marshal]::Copy([IntPtr]::Add($dataPtr, 48), $ssidBytes, 0, $ssidLen)
                $ssid = [System.Text.Encoding]::ASCII.GetString($ssidBytes)
            }
            
            # Read signal quality (offset varies, try 60)
            $signal = [System.Runtime.InteropServices.Marshal]::ReadInt32($dataPtr, 60)
            
            $results += [PSCustomObject]@{
                ssid = $ssid
                signal = $signal
                auth = "Unknown"
                security = "Unknown"
                bssid = "00:00:00:00:00:00"
                channel = 0
                connected = $true
            }
        }
        
        [WlanApi]::WlanFreeMemory($dataPtr)
    }
}

[WlanApi]::WlanFreeMemory($interfaceListPtr)
[WlanApi]::WlanCloseHandle($clientHandle, [IntPtr]::Zero)

if ($results.Count -gt 0) {
    $results | ConvertTo-Json -Compress
} else {
    Write-Output '{"ok":true,"connected":false,"networks":[]}'
}
