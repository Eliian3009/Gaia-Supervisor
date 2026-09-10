# Wi-Fi scan via Native WLAN API - Debug version
# Tests if WlanGetAvailableNetworkList returns any data

Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;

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
Write-Output "WlanOpenHandle: result=$result, handle=$clientHandle, version=$negotiatedVersion"

if ($result -ne 0) {
    Write-Output "ERROR: WlanOpenHandle failed"
    exit 1
}

$interfaceListPtr = [IntPtr]::Zero
$result = [WlanApi]::WlanEnumInterfaces($clientHandle, [IntPtr]::Zero, [ref]$interfaceListPtr)
Write-Output "WlanEnumInterfaces: result=$result, ptr=$interfaceListPtr"

if ($result -ne 0) {
    Write-Output "ERROR: WlanEnumInterfaces failed"
    [WlanApi]::WlanCloseHandle($clientHandle, [IntPtr]::Zero)
    exit 1
}

$numInterfaces = [System.Runtime.InteropServices.Marshal]::ReadInt32($interfaceListPtr, 0)
$numIndex = [System.Runtime.InteropServices.Marshal]::ReadInt32($interfaceListPtr, 4)
Write-Output "Number of interfaces: $numInterfaces, Index: $numIndex"

$ifaceSize = 16 + 512 + 4

for ($i = 0; $i -lt $numInterfaces; $i++) {
    $ifacePtr = [IntPtr]::Add($interfaceListPtr, 8 + $i * $ifaceSize)
    $ifaceGuid = [System.Runtime.InteropServices.Marshal]::PtrToStructure($ifacePtr, [Type][Guid])
    Write-Output "Interface $i : GUID=$ifaceGuid"
    
    $networkListPtr = [IntPtr]::Zero
    $result = [WlanApi]::WlanGetAvailableNetworkList($clientHandle, [ref]$ifaceGuid, 1, [IntPtr]::Zero, [ref]$networkListPtr)
    Write-Output "  WlanGetAvailableNetworkList: result=$result, ptr=$networkListPtr"
    
    if ($result -eq 0 -and $networkListPtr -ne [IntPtr]::Zero) {
        $numNetworks = [System.Runtime.InteropServices.Marshal]::ReadInt32($networkListPtr, 0)
        $netIndex = [System.Runtime.InteropServices.Marshal]::ReadInt32($networkListPtr, 4)
        Write-Output "  Number of networks: $numNetworks, Index: $netIndex"
        
        # Try to read first network
        if ($numNetworks -gt 0) {
            $netPtr = [IntPtr]::Add($networkListPtr, 8)
            $ssidLength = [System.Runtime.InteropServices.Marshal]::ReadInt32($netPtr, 512)
            Write-Output "  First network SSID length: $ssidLength"
            
            if ($ssidLength -gt 0 -and $ssidLength -le 32) {
                $ssidBytes = New-Object byte[] $ssidLength
                [System.Runtime.InteropServices.Marshal]::Copy([IntPtr]::Add($netPtr, 516), $ssidBytes, 0, $ssidLength)
                $ssid = [System.Text.Encoding]::ASCII.GetString($ssidBytes)
                Write-Output "  First network SSID: $ssid"
            }
        }
        
        [WlanApi]::WlanFreeMemory($networkListPtr)
    } else {
        Write-Output "  No networks or error (Win32 error: $([System.Runtime.InteropServices.Marshal]::GetLastWin32Error()))"
    }
}

[WlanApi]::WlanFreeMemory($interfaceListPtr)
[WlanApi]::WlanCloseHandle($clientHandle, [IntPtr]::Zero)
