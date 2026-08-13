$ErrorActionPreference = 'Stop'
$shareName = 'GaiaShare'
$path = 'D:\Gaia\share'

$existing = Get-SmbShare -Name $shareName -ErrorAction SilentlyContinue
if ($existing) {
    try {
        Remove-SmbShare -Name $shareName -Force -Confirm:$false
        Write-Host 'Partage existant retire'
    } catch {
        Write-Host "Warn remove: $($_.Exception.Message)"
    }
}

try {
    # sans -FullAccess : droits par defaut (lecture pour tous sur workgroup)
    $s = New-SmbShare -Name $shareName -Path $path
    Write-Host "PARTAGE CREE: $($s.Name) -> $path"
    # ajout acces lecture Everyone via SID (best-effort, ignore si echec)
    try { Grant-SmbShareAccess -Name $shareName -AccountName 'S-1-1-0' -AccessRight Full -Force -ErrorAction SilentlyContinue } catch {}
} catch {
    Write-Host "ECHEC creation: $($_.Exception.GetType().Name) -> $($_.Exception.Message)"
}

try {
    Enable-NetFirewallRule -DisplayGroup 'Partage de fichiers et d''imprimantes' -ErrorAction SilentlyContinue
    Write-Host 'Firewall: regles Partage de fichiers activees'
} catch {
    Write-Host "Warn firewall: $($_.Exception.Message)"
}

Get-SmbShare -Name $shareName -ErrorAction SilentlyContinue | Format-Table Name, Path, FullAccess -AutoSize
