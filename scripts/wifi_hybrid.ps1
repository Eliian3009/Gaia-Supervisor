# Wi-Fi scan - Hybrid approach (No elevation required for status)
# Gets connected status via Get-NetConnectionProfile
# Falls back to netsh for network list (requires location service OR admin)

$ErrorActionPreference = "SilentlyContinue"

# Get connected Wi-Fi profile (works without elevation)
$profiles = Get-NetConnectionProfile -ErrorAction SilentlyContinue | Where-Object { $_.InterfaceAlias -like '*Wi-Fi*' }

$results = @()

foreach ($prof in $profiles) {
    $ssid = $prof.Name
    $iface = $prof.InterfaceAlias
    
    # Skip unidentified networks
    if ($ssid -match 'non identifi' -or $ssid -match 'Unknown') {
        # Try to get SSID from adapter name
        $ssid = "Wi-Fi Connected"
    }
    
    $results += [PSCustomObject]@{
        ssid = $ssid
        signal = 0
        auth = "Unknown"
        security = "Unknown"
        bssid = "00:00:00:00:00:00"
        channel = 0
        connected = $true
    }
}

# Try to get available networks (requires location service)
$networks = netsh wlan show networks mode=bssid 2>&1
if ($LASTEXITCODE -eq 0) {
    $currentSsid = ""
    $currentSignal = 0
    $currentAuth = ""
    $currentBssid = ""
    $currentChannel = 0
    
    foreach ($line in $networks) {
        if ($line -match 'SSID\s+\d+\s*:\s*(.+)') {
            $currentSsid = $Matches[1].Trim()
        }
        if ($line -match 'Authentication\s*:\s*(.+)') {
            $currentAuth = $Matches[1].Trim()
        }
        if ($line -match 'BSSID\s+\d+\s*:\s*(.+)') {
            $currentBssid = $Matches[1].Trim()
        }
        if ($line -match 'Signal\s*:\s*(\d+)%') {
            $currentSignal = [int]$Matches[1]
        }
        if ($line -match 'Channel\s*:\s*(\d+)') {
            $currentChannel = [int]$Matches[1]
        }
        
        if ($currentSsid -and $currentBssid -and $currentBssid -ne "00:00:00:00:00:00") {
            # Check if already in results
            $exists = $false
            foreach ($r in $results) {
                if ($r.ssid -eq $currentSsid) { $exists = $true; break }
            }
            if (-not $exists) {
                $results += [PSCustomObject]@{
                    ssid = $currentSsid
                    signal = $currentSignal
                    auth = $currentAuth
                    security = $currentAuth
                    bssid = $currentBssid
                    channel = $currentChannel
                    connected = $false
                }
            }
            $currentSsid = ""
            $currentBssid = ""
        }
    }
}

# Output
if ($results.Count -gt 0) {
    $results | Sort-Object signal -Descending | ForEach-Object {
        "$($_.ssid)|$($_.signal)|$($_.auth)|$($_.bssid)|$($_.channel)|$($_.connected)"
    }
} else {
    Write-Output "NO_NETWORKS"
}
